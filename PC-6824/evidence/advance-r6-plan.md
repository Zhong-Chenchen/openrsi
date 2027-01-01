# r6 natural-scaling CUDA design lock

Created 2027-01-01T04:48:32Z after reading `../research/control/r6-6824-advance.txt`. This is a local continuation of PC-6824 and is not a publication or a model-selection record.

The run uses the reconstructed LayerNorm ALIGNN entry point `scripts/train.py`, the same S19 nested split (`partition` with random state 0, then `subset(pool, fraction, draw)`), and the same optimizer and graph settings already used for the 8036 CPU baseline. The three fixed training sizes are fraction 0.01 (8,036 structures), 0.03 (24,110), and 0.1 (80,366). Every run uses `draw=0`, torch seed 123, 25 epochs, batch size 16 with `drop_last=True`, `max_pairs=20000`, and a fixed 256-row ID and H-free prediction probe. The requested CUDA devices are physical 0, 4, and 6. Physical 7 is reserved for the coordinating session. The device assignment is recorded at launch and is not changed by H results.

Training is label blind with respect to the H target. `has_h.npy` defines the H rows. The design script checks that `source_y.npy[hydrogen]` is all NaN, that training and ID rows are finite, and that every selected training subset is disjoint from the H rows. The fitting loop receives only source rows. H predictions are emitted after the final epoch as an unlabeled diagnostic. No H labels are read for fitting, early stopping, checkpoint choice, hyperparameter choice, or correction. The three runs are fixed before any H prediction is generated.

The executable lock is `scripts/advance_r6_plan.py`. Its JSON output is `local/advance-r6/design.json`, including code and cache SHA-256 values, split row and entry-ID digests, and the full run parameters. The GPU preflight is `local/advance-r6/gpu-preflight-20270101T0448Z.txt`. At preflight, physical 0, 4, and 6 had 2 MiB allocated and 0% utilization. Physical 7 was already occupied by the coordinating session and is reserved.

The intended launch commands are

```sh
CUDA_VISIBLE_DEVICES=0 python3 -u scripts/train.py local/advance-r6/ref-8036-cuda --fraction 0.01 --draw 0 --seed 123 --epochs 25 --device cuda --max-pairs 20000 --probe 256
CUDA_VISIBLE_DEVICES=4 python3 -u scripts/train.py local/advance-r6/ref-24110-cuda --fraction 0.03 --draw 0 --seed 123 --epochs 25 --device cuda --max-pairs 20000 --probe 256
CUDA_VISIBLE_DEVICES=6 python3 -u scripts/train.py local/advance-r6/ref-80366-cuda --fraction 0.1 --draw 0 --seed 123 --epochs 25 --device cuda --max-pairs 20000 --probe 256
```

Each run must preserve `progress.jsonl`, `latest.pt`, `probes.npz`, `report.json`, stdout, stderr, and a launch manifest. A run is considered complete only after a fresh CUDA forward sanity check, a checkpoint/report hash, and an independent scoring script have been saved.
