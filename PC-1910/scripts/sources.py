"""Download public inputs for the independent work or verify an offline copy."""
import argparse
from pathlib import Path

from baseline import ARCHIVE, ARCHIVE_HASH, check_file, retrieve
from gnome_support import SUMMARY, DIGEST
from structures import MP, MP_HASH


SOURCES = [
    (ARCHIVE, 'https://ndownloader.figshare.com/files/38521619', ARCHIVE_HASH),
    (MP, 'https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz', MP_HASH),
    (SUMMARY, 'https://storage.googleapis.com/gdm_materials_discovery/gnome_data/'
              'stable_materials_summary.csv?generation=1733766213874196', DIGEST),
    (Path('.cache/data/unary.json'), 'https://raw.githubusercontent.com/usnistgov/jarvis/'
     '48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json',
     'c1072ce55297a814774e8d151cf5160b38eb88f13930be29917d2e95f1ecc583'),
]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    for path, url, digest in SOURCES:
        if args.offline:
            check_file(path, digest)
            print(path, digest)
        else:
            retrieve(path, url, digest)
