# Checkpoint and embedding-swap audit

Audit timestamp: 2026-12-30T03:22Z–03:31Z (UTC). This stage was run by GPT-6.1 Terra at ultra reasoning effort. The audit is read-only with respect to model code and data. No H formation-energy values were opened, and scripts/check_pathways.py was not executed because the 8,036-row fit is incomplete.

## ref-8036 checkpoint

The only files in local/experiments/ref-8036/ are latest.pt and progress.jsonl. There is no report.json, probes.npz, or latest.partial. No matching training process was present in ps at the audit time. The checkpoint SHA-256 is f6a7913b81ab66b41d92141903e519789739abf4eaefb6d9c6648875ea0a1ec6.

torch.load(..., weights_only=True, map_location='cpu') returned only the keys config, history, model, optimizer, rng, and scheduler. The configuration is the recorded 8,036-row source-only run with fraction=0.01, draw=0, seed=123, epochs=25, batch_size=16, drop_last=true, steps_per_epoch=502, max_pairs=20000, id_h_probe=256, device=cpu, lr=0.001, decay=1e-5, OneCycle scheduling, PyTorch 2.6.0+cu124, and NumPy 2.0.1.

The checkpoint has 17 history entries, epochs 1 through 17, and progress.jsonl has exactly the same 17 epoch records. The last completed epoch is 17 at 2026-12-29T21:26:57+00:00, with online train MAE 0.06832318856896633 and learning rate 0.00043270845442110536. The scheduler reports total_steps=12550, last_epoch=8534, and step_count=8535, exactly matching 17 * 502 = 8534 completed updates. This is a valid resume point, but it is not a completed 25-epoch fit. The normal resume entry point is scripts/train.py local/experiments/ref-8036 --fraction 0.01 --seed 123 --draw 0 --epochs 25 --device cpu --max-pairs 20000 --probe 256 with the original environment variables and output redirection. A later stage must finish this resume before running the pathway checker or producing the final probes.

## Configuration, split, and code identity

The ids_sha256 stored in the checkpoint is 637b1594b317c2596371e3b9dad4ddcf67f168286cb99af741f5c3ec2a7006c6. Recomputing partition() and subset() from local/oqmd/has_h.npy and local/oqmd/ids.npy without opening source_y.npy gave 803,669 source-pool rows, 200,918 ID-heldout rows, and 13,863 H-containing rows. The recomputed 8,036-row digest is exactly the checkpoint digest. The analogous current digests are 80-row 346158c0162fd38b0c437afdd04d4bf4c8952f75e040b08a25becc85b37fb9bb and 803-row ac9b7eaf258a3e7281dd5afc7e80694915a4e99a86857336311fca0716266710, matching the completed-fit configuration records.

The four code hashes in the checkpoint were recomputed against the current working tree and all match:

    alignn_model.py  81aeff38643b96d8ad7ba67d239cef66bf59d80ca3138a5face3771ff4bd82a1
    splits.py        c9e828509b964dad3cd8604b6face978f5b4015f9d945841ada4a3b66c106014
    crystal_graph.py 292fb92e3f6b6234dc130724b09972d0220696e0ccb4436862a72b10e5149560
    neighbors.cpp    180f6e55bf5a3631bc8998a779cfbe91154c72b74d64be0a214e34db8d51f163

The checkpoint model contains 108 tensors and the optimizer contains 102 parameter-state entries. No label array or prediction probe is stored in latest.pt.

## swap-80-803 and probe-index audit

local/experiments/swap-80-803-01/ completed both fits. Its stderr is a: ref-80 finished and b: ref-803 finished. The report and both NPZ files use 256 ID rows and 256 H-containing rows drawn with RandomState(6824). Recomputing the row order from has_h.npy and ids.npy produced the report's ID digest ff97ae1f2d05f6f91b17fb59a2816703b15629daa776ac0198ee9d4d586572b1 and H-row digest b8fb9f73240ca2c98d090f56d9dd79c7f83cd8413f0d13c2199cb4411d21505d. Both source-fit probes.npz files have the same row arrays, and both swap NPZ files have the same row arrays. Their array fingerprints recompute to aa61ac8c...bf169b for side A and ee297bec...4abcb3 for side B, matching the report. These NPZ files contain predictions and row indices only. No reference energies were used or loaded in this audit.

results/pathways-80-803.json and local/verify/pathways-02.json are byte-for-byte identical with SHA-256 defa75c312a3b70a0d45429d94b0afd10c76a5a691d0d30b40c4ff5e0c77736c. The results retain changed_private_entries=0 for both fits, with 125 and 1,250 optimizer steps for the 80- and 803-row fits respectively. The pathway result is therefore reproducibly tied to the completed fits and does not certify ref-8036.

## Recovery finding and label handling

The recoverable issue is an interrupted ref-8036 run after epoch 17. Because check_pathways.py explicitly requires len(history) == config['epochs'], it will reject this checkpoint until the remaining eight epochs finish and report.json/probes.npz are written. No source code change is indicated. The audit only read checkpoint metadata, Boolean H-presence, structure IDs, and unlabeled predictions. It did not read individual H formation energies, did not evaluate H errors, and did not run a target-label-dependent command.

