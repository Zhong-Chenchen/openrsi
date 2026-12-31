"""Check capital phone aggregates against the public workbook and PNS ZIP hash."""

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
import io
from pathlib import Path
import tarfile

import openpyxl


ROOT = Path(__file__).resolve().parents[2]
PNS_SHA256 = '623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913'


def file_hash(path):
    digest = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pns-archive', type=Path, default=ROOT / '.cache/pns2013/PNS_2013.zip')
    parser.add_argument('--phone-archive', type=Path, default=ROOT / '.cache/literature/mobile-src.tar.gz')
    parser.add_argument('--paired-table', type=Path, default=ROOT / 'results/pns_cdr_paired/paired_capitals.csv')
    args = parser.parse_args()

    pns_hash = file_hash(args.pns_archive)
    if pns_hash != PNS_SHA256:
        raise ValueError('PNS archive hash differs from the independently recorded value')
    with args.paired_table.open(newline='', encoding='utf-8') as stream:
        capitals = list(csv.DictReader(stream))
    with tarfile.open(args.phone_archive) as archive:
        workbook_bytes = archive.extractfile('data-scaling.xlsx').read()
    book = openpyxl.load_workbook(io.BytesIO(workbook_bytes), read_only=True, data_only=True)
    try:
        rows = book['Completo'].iter_rows(max_row=101, max_col=28, values_only=True)
        header = next(rows)
        workbook_rows = [dict(zip(header, row)) for row in rows]
    finally:
        book.close()

    phone = {str(int(row['Code'])): row for row in workbook_rows}
    capital_codes = {row['ibge_code'] for row in capitals}
    if len(phone) != len(workbook_rows) or len(capitals) != 26 or len(capital_codes) != 26:
        raise ValueError('Unexpected number of unique phone records or capitals')
    for row in capitals:
        original = phone[row['ibge_code']]
        if Decimal(str(original['K'])) != Decimal(row['phone_w']):
            raise ValueError(f"Phone mean differs for {row['ibge_code']}")
        if int(original['Users']) != int(row['phone_sample_users']):
            raise ValueError(f"Phone sample count differs for {row['ibge_code']}")
    print('PNS archive SHA-256', pns_hash)
    print('Phone archive SHA-256', file_hash(args.phone_archive))
    print('Paired table SHA-256', file_hash(args.paired_table))
    print('26 unique capital codes agree with phone workbook K and Users')
    print('PNS records were not processed by this file-hash check')


if __name__ == '__main__':
    main()
