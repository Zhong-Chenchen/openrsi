"""Verify both H swaps with unmodified ALIGNN.forward and a post-embedding hook."""
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import torch
from predict import HERE,unpack,read_fit,batches,TARGET_N


@torch.no_grad()
def check(seed, size, device, sample):
    old = read_fit(f'cuda-{seed}-8036')[0].to(device)
    new = read_fit(f'cuda-{seed}-{size}')[0].to(device)
    with np.load(HERE/'paths'/f'swap-{seed}-{size}.npz') as pack:
        expected = pack['values'].sum(axis=2)
    with TemporaryDirectory() as d:
        ids,table,graphs,_ = unpack(Path(d))
        ref = np.arange(len(ids))
        if sample:
            ref = np.r_[np.arange(0,TARGET_N,53), np.arange(TARGET_N,len(ids))]
        table = table.to(device)
        output = []
        for i in range(0,len(ref),16):
            it = (graphs[j] for j in ref[i:i+16])
            for batch in batches(it,70000):
                b = batch.to(device)
                values = []
                for donor,receiver in [(old,old),(old,new),(new,old),(new,new)]:
                    if donor is receiver:
                        values.append(receiver(b,table))
                    else:
                        def swap(module,inputs,received):
                            return torch.where((b.species==1)[:,None],donor.atom_embedding(*inputs),received)
                        handle = receiver.atom_embedding.register_forward_hook(swap)
                        try:
                            values.append(receiver(b,table))
                        finally:
                            handle.remove()
                output.append(torch.stack(values,dim=1).cpu().numpy())
        maxdiff=abs(np.vstack(output)-expected[ref]).max()
        assert maxdiff<3e-5,maxdiff
        print(seed,size,len(ref),'x 4 hook replay maximum',maxdiff,flush=True)


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--sample',action='store_true')
    cli.add_argument('--device',default='cpu')
    cli.add_argument('--seed',choices=[42,123],type=int,nargs='+',default=[42,123])
    args=cli.parse_args()
    torch.set_num_threads(1)
    for seed in args.seed:
        for size in [24110,80366]:
            check(seed,size,args.device,args.sample)
