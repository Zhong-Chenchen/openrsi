"""Source-only, checkpointable training for the reconstructed OQMD ALIGNN."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import time

import numpy as np
import torch

from alignn_model import ALIGNN, batch_graphs, cgcnn_table, optimizer_for
from crystal_graph import CrystalGraphs
from splits import partition, subset, digest


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def save(state, filename):
    partial = filename.with_suffix('.partial')
    torch.save(state, partial)
    partial.replace(filename)


def batches(structures, max_pairs):
    """Bound memory without changing the effective optimizer batch size."""
    work = []
    n = 0
    for graph in structures:
        _, src, dst, _ = graph
        cost = int(np.bincount(src) @ np.bincount(dst))
        if n + cost > max_pairs and work:
            yield batch_graphs(work)
            work, n = [], 0
        work.append(graph)
        n += cost
    if work:
        yield batch_graphs(work)


@torch.no_grad()
def predict(model, table, graphs, rows, max_pairs):
    model.eval()
    pred = []
    for first in range(0, len(rows), 16):
        items = (graphs[i] for i in rows[first:first+16])
        for batch in batches(items, max_pairs):
            pred.append(model(batch.to(table.device), table).cpu().numpy())
    return np.concatenate(pred)


def step(model, table, graphs, rows, source_y, opt, scheduler, max_pairs):
    opt.zero_grad(set_to_none=True)
    truth = torch.tensor(source_y[rows], device=table.device, dtype=table.dtype)
    offset = 0
    train_mae = torch.zeros((), device=table.device)
    for batch in batches((graphs[i] for i in rows), max_pairs):
        y = model(batch.to(table.device), table)
        error = y - truth[offset:offset+len(y)]
        (error.square().sum() / len(rows)).backward()
        train_mae += error.detach().abs().sum()
        offset += len(y)
    if offset != len(rows):
        raise ValueError('A graph disappeared during batching')
    opt.step()
    scheduler.step()
    return train_mae / len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--cache', type=Path, default=Path('local/oqmd'))
    parser.add_argument('--fraction', type=float, required=True)
    parser.add_argument('--seed', type=int, default=123)
    parser.add_argument('--draw', type=int, default=0)
    parser.add_argument('--epochs', type=int, default=25)
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    parser.add_argument('--max-pairs', type=int, default=20000)
    parser.add_argument('--probe', type=int, default=256, help='Diagnostic rows per split, no H labels')
    args = parser.parse_args()
    torch.set_num_threads(1)
    pool, heldout, hydrogen = partition(args.cache)
    train = subset(pool, args.fraction, args.draw)
    source_y = np.load(args.cache / 'source_y.npy', mmap_mode='r')
    assert np.isnan(source_y[hydrogen]).all()
    assert np.isfinite(source_y[train]).all() and np.isfinite(source_y[heldout]).all()
    ids = np.load(args.cache / 'ids.npy', mmap_mode='r')
    graphs = CrystalGraphs(args.cache)
    torch.manual_seed(args.seed)
    table = cgcnn_table(Path('local/web/jarvis.whl')).to(args.device)
    model = ALIGNN().to(args.device)
    torch.manual_seed(args.seed)
    loader = torch.utils.data.DataLoader(train, batch_size=16, shuffle=True,
                                         num_workers=0, drop_last=True)
    opt, scheduler = optimizer_for(model, len(loader), args.epochs)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    scripts = Path(__file__).resolve().parent
    hashes = {name: sha256((scripts / name).read_bytes()).hexdigest()
              for name in ['alignn_model.py', 'splits.py', 'crystal_graph.py', 'neighbors.cpp']}
    config = dict(n=len(train), fraction=args.fraction, seed=args.seed, draw=args.draw,
                  epochs=args.epochs, device=args.device, batch_size=16, drop_last=True,
                  steps_per_epoch=len(loader), max_pairs=args.max_pairs, id_h_probe=args.probe,
                  ids_sha256=digest(ids[train]), lr=0.001, decay=0.00001, scheduler='onecycle',
                  torch=str(torch.__version__), numpy=np.__version__, code=hashes)
    log = out / 'progress.jsonl'
    checkpoint = out / 'latest.pt'
    history = []
    if checkpoint.exists():
        state = torch.load(checkpoint, weights_only=True, map_location='cpu')
        if state['config'] != config:
            raise ValueError('Resume with the original code and settings')
        model.load_state_dict(state['model'])
        opt.load_state_dict(state['optimizer'])
        scheduler.load_state_dict(state['scheduler'])
        torch.set_rng_state(state['rng'])
        history = state['history']
        del state
    print(json.dumps(dict(start_utc=utc(), resume_at=len(history), **config)), flush=True)
    for epoch in range(len(history) + 1, args.epochs+1):
        t0 = time.perf_counter()
        model.train()
        total = torch.zeros((), device=args.device)
        for batch_id, indices in enumerate(loader):
            loss = step(model, table, graphs, indices.numpy(), source_y, opt, scheduler, args.max_pairs)
            total += loss
            if (batch_id + 1) % 250 == 0:
                print(json.dumps(dict(t=utc(), epoch=epoch, batch=batch_id + 1,
                                      online_mae=total.item() / (batch_id + 1))), flush=True)
        mae = total.item() / len(loader)
        if not np.isfinite(mae):
            raise FloatingPointError(f'Non-finite training error at epoch {epoch}')
        result = dict(epoch=epoch, online_train_mae=mae, lr_after=scheduler.get_last_lr()[0],
                      seconds=time.perf_counter()-t0, utc=utc(),
                      rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        history.append(result)
        save(dict(config=config, model=model.state_dict(), optimizer=opt.state_dict(),
                  scheduler=scheduler.state_dict(), rng=torch.get_rng_state(), history=history), checkpoint)
        with log.open('a') as record:
            record.write(json.dumps(result) + '\n')
        print(json.dumps(result), flush=True)
    # The probes have a common random order and use the final epoch only.
    rng = np.random.RandomState(6824)
    id_rows = rng.permutation(heldout)[:args.probe]
    h_rows = rng.permutation(hydrogen)[:args.probe]
    id_pred = predict(model, table, graphs, id_rows, args.max_pairs)
    h_pred = predict(model, table, graphs, h_rows, args.max_pairs)
    if not (np.isfinite(id_pred).all() and np.isfinite(h_pred).all()):
        raise ValueError('Non-finite probe predictions')
    np.savez(out / 'probes.npz', id_rows=id_rows, h_rows=h_rows, id_pred=id_pred, h_pred=h_pred)
    id_errors = id_pred - source_y[id_rows]
    metrics = dict(id_mae=float(np.mean(np.abs(id_errors))), id_bias=float(id_errors.mean()),
                   h_prediction_mean=float(np.mean(h_pred, dtype=float)),
                   h_prediction_sd=float(np.std(h_pred, dtype=float)),
                   id_prediction_mean=float(np.mean(id_pred, dtype=float)),
                   h_rows_sha256=digest(ids[h_rows]), id_rows_sha256=digest(ids[id_rows]))
    result = dict(config=config, epochs=history, probes=metrics, end_utc=utc())
    (out / 'report.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(metrics), flush=True)


if __name__ == '__main__':
    main()
