"""Archive the independent ID control with explicit entry IDs."""
import json
from hashlib import sha256
from pathlib import Path

import numpy as np


def digest(values):
    return sha256(np.asarray(values, dtype='<i8').tobytes()).hexdigest()


def main():
    source = Path('local/q-id-negative-control.npz')
    with np.load(source, allow_pickle=False) as data:
        arrays = {key: data[key] for key in data.files}
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    id_rows = arrays['id_rows'].astype(np.int64)
    entry_ids = ids[id_rows].copy()
    if len(np.unique(entry_ids)) != len(entry_ids):
        raise ValueError('duplicate ID entry IDs')
    arrays['id_entry_ids'] = entry_ids
    out = Path('results/q-id-negative-control.npz')
    tmp = out.with_suffix('.tmp')
    with tmp.open('wb') as dst:
        np.savez_compressed(dst, **arrays)
    tmp.replace(out)
    manifest = json.loads(Path('local/q-id-negative-control.json').read_text())
    manifest['id_rows_sha256'] = digest(id_rows)
    manifest['id_entry_ids_sha256'] = digest(entry_ids)
    manifest['raw_matrix_source'] = str(source)
    Path('results/q-id-negative-control.json').write_text(json.dumps(manifest, indent=2) + chr(10))
    print(json.dumps(dict(id_rows=len(id_rows), id_entry_ids_sha256=manifest['id_entry_ids_sha256'],
                          out=str(out)), indent=2))


if __name__ == '__main__':
    main()
