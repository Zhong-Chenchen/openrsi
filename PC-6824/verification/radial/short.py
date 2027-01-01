"""Short schedules on larger source pools with the same 12,550 optimizer updates."""
import argparse
import json
import sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path.cwd()/'scripts'))
from train import (ALIGNN, CrystalGraphs, cgcnn_table, digest, optimizer_for, partition, predict,
                   save, sha256, step, subset, utc)

STEPS = 12550


def run(out, seed, size):
    cache = Path('local/oqmd')
    ids = np.load(cache/'ids.npy', mmap_mode='r')
    source_y = np.load(cache/'source_y.npy', mmap_mode='r')
    pool, held, hydrogen = partition(cache)
    assert np.isnan(source_y[hydrogen]).all()
    train = subset(pool, {24110:.03, 80366:.1}[size], 0)
    assert len(train) == size and np.isfinite(source_y[train]).all()
    cap = {42:100000,123:20000}[seed]
    graph = CrystalGraphs(cache)
    torch.manual_seed(seed)
    table = cgcnn_table(Path('local/web/jarvis.whl')).to('cuda')
    model = ALIGNN().to('cuda')
    torch.manual_seed(seed)
    loader = torch.utils.data.DataLoader(train, batch_size=16, shuffle=True, num_workers=0, drop_last=True)
    opt, scheduler = optimizer_for(model, 502, 25)
    assert scheduler.total_steps == STEPS
    config = dict(seed=seed, n=size, batch_size=16, updates=STEPS, max_pairs=cap, draw=0,
                  drop_last=True, ids_sha256=digest(ids[train]), torch=str(torch.__version__),
                  numpy=np.__version__, lr=.001, decay=.00001, device='cuda',
                  sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    out.mkdir(exist_ok=True)
    checkpoint = out/'latest.pt'
    epoch = complete = 0
    history = []
    freq = np.zeros(len(ids), dtype=int)
    if checkpoint.exists():
        state = torch.load(checkpoint, map_location='cpu', weights_only=True)
        assert state['config'] == config
        model.load_state_dict(state['model'])
        opt.load_state_dict(state['optimizer'])
        scheduler.load_state_dict(state['scheduler'])
        torch.set_rng_state(state['rng'])
        history = state['history']
        complete = scheduler.last_epoch
        epoch = len(history)
        freq = state['seen'].numpy()
        del state
    print(json.dumps(dict(start=utc(), resume=complete, **config)))
    while complete < STEPS:
        model.train()
        epoch += 1
        partial = min(STEPS-complete, len(loader))
        total = torch.zeros((), device='cuda')
        for j, portion in enumerate(loader, start=1):
            rows = portion.numpy()
            freq[rows] += 1
            total += step(model, table, graph, rows, source_y, opt, scheduler, cap)
            complete += 1
            if j % 250 == 0:
                print(utc(), complete, total.item()/j, flush=True)
            if j == partial:
                break
        rec = dict(epoch=epoch, updates=complete, batches=partial, utc=utc(),
                   online_mae=total.item()/partial, lr_after=scheduler.get_last_lr()[0],
                   records_seen=int((freq>0).sum()))
        history.append(rec)
        assert scheduler.last_epoch == complete
        save(dict(config=config, history=history, model=model.state_dict(), optimizer=opt.state_dict(),
                  scheduler=scheduler.state_dict(), rng=torch.get_rng_state(),
                  seen=torch.from_numpy(freq)), checkpoint)
        print(json.dumps(rec), flush=True)
    assert freq.sum() == freq[train].sum() == STEPS * 16
    rng = np.random.RandomState(6824)
    id_rows = rng.permutation(held)[:256]
    h_rows = rng.permutation(hydrogen)[:256]
    id_pred = predict(model, table, graph, id_rows, cap)
    h_pred = predict(model, table, graph, h_rows, cap)
    np.savez(out/'probes.npz', id_rows=id_rows, h_rows=h_rows, id_pred=id_pred, h_pred=h_pred)
    report = dict(config=config, epochs=history, end_utc=utc(),
                  seen_histogram=np.bincount(freq[train]).tolist(),
                  id_mae=float(np.mean(abs(id_pred-source_y[id_rows]))))
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(report['end_utc'], report['id_mae'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('out', type=Path)
    cli.add_argument('--seed', type=int, required=True, choices=[42,123])
    cli.add_argument('--n', type=int, required=True, choices=[24110,80366])
    args = cli.parse_args()
    torch.set_num_threads(1)
    run(args.out, args.seed, args.n)
