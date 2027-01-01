"""Archive label-blind q predictions with explicit row-to-entry mapping."""
import json
from hashlib import sha256
from pathlib import Path

import numpy as np


def digest(values):
    return sha256(np.asarray(values, dtype='<i8').tobytes()).hexdigest()


def main():
    source = Path('local/q-intervention-raw.npz')
    manifest_source = Path('local/q-intervention-raw.json')
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    with np.load(source, allow_pickle=False) as data:
        arrays = {key: data[key] for key in data.files}
    h_rows = arrays['h_rows'].astype(np.int64)
    id_rows = arrays['id_rows'].astype(np.int64)
    h_ids, id_ids = ids[h_rows].copy(), ids[id_rows].copy()
    if len(np.unique(h_ids)) != len(h_ids) or len(np.unique(id_ids)) != len(id_ids):
        raise ValueError('duplicate entry IDs')
    arrays['h_entry_ids'] = h_ids
    arrays['id_entry_ids'] = id_ids
    out = Path('results/q-intervention-raw.npz')
    tmp = out.with_suffix('.tmp')
    with tmp.open('wb') as dst:
        np.savez_compressed(dst, **arrays)
    tmp.replace(out)
    manifest = json.loads(manifest_source.read_text())
    manifest['h_rows_sha256'] = digest(h_rows)
    manifest['id_rows_sha256'] = digest(id_rows)
    manifest['h_entry_ids_sha256'] = digest(h_ids)
    manifest['id_entry_ids_sha256'] = digest(id_ids)
    manifest['raw_matrix_source'] = str(source)
    Path('results/q-intervention-raw.json').write_text(json.dumps(manifest, indent=2) + chr(10))
    print(json.dumps(dict(h_rows=len(h_rows), id_rows=len(id_rows),
                          h_entry_ids_sha256=manifest['h_entry_ids_sha256'],
                          id_entry_ids_sha256=manifest['id_entry_ids_sha256'],
                          out=str(out)), indent=2))


if __name__ == '__main__':
    main()
