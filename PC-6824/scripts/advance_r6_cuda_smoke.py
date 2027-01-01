#!/usr/bin/env python3
"""Run one label-free ALIGNN forward/backward batch on a selected CUDA card."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import torch

from alignn_model import ALIGNN, batch_graphs, cgcnn_table
from crystal_graph import CrystalGraphs
from splits import partition, subset


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError('CUDA is unavailable')
    torch.set_num_threads(1)
    device = torch.device('cuda')
    cache = Path('local/oqmd')
    pool, _, hydrogen = partition(cache)
    rows = subset(pool, 0.01, 0)[:2]
    if np.intersect1d(rows, hydrogen).size:
        raise AssertionError('smoke rows include H')
    graphs = CrystalGraphs(cache)
    batch = batch_graphs([graphs[int(i)] for i in rows]).to(device)
    table = cgcnn_table(Path('local/web/jarvis.whl')).to(device)
    torch.manual_seed(123)
    model = ALIGNN().to(device)
    model.train()
    prediction = model(batch, table)
    loss = prediction.square().mean()
    loss.backward()
    grads = [parameter.grad for parameter in model.parameters() if parameter.grad is not None]
    result = {
        'utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'cuda_device': torch.cuda.get_device_name(device),
        'visible_device_count': torch.cuda.device_count(),
        'rows': rows.tolist(),
        'batch_structures': int(len(batch.sizes)),
        'batch_atoms': int(len(batch.species)),
        'batch_edges': int(len(batch.src)),
        'prediction': prediction.detach().cpu().tolist(),
        'loss': float(loss.detach().cpu()),
        'all_finite': bool(torch.isfinite(prediction).all() and all(torch.isfinite(g).all() for g in grads)),
        'gradient_tensors': len(grads),
    }
    if not result['all_finite']:
        raise FloatingPointError('non-finite CUDA smoke result')
    out = Path('local/advance-r6/cuda-smoke.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
