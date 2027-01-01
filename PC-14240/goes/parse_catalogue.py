#!/usr/bin/env python3
"""Normalize the pinned AFINO CSV and verify identity with rendered HTML."""
from html.parser import HTMLParser
from pathlib import Path
import csv
import datetime as dt
import json
import collections

HERE = Path(__file__).resolve().parent
HEADERS = ['date','class','instrument','start','end','waveband','bic01','bic02',
           'bic21','detection','p0','p1','p2','period_s','width','flags','plot','helioviewer']

class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.table = False
        self.row = None
        self.cell = None
        self.href = None
        self.rows = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'table' and attrs.get('id') == 'catalogue': self.table = True
        if not self.table: return
        if tag == 'tr': self.row = []
        if tag == 'td': self.cell = []; self.href = None
        if tag == 'a' and self.cell is not None: self.href = attrs.get('href')
    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)
    def handle_endtag(self, tag):
        if tag == 'td' and self.cell is not None:
            self.row.append(self.href or ''.join(self.cell).strip())
            self.cell = None
        elif tag == 'tr' and self.row:
            self.rows.append(self.row); self.row = None
        elif tag == 'table' and self.table: self.table = False

def main():
    source=list(csv.DictReader((HERE/'data/afino-master.csv').open(newline='')))
    htmlpath=HERE/'data/afino_20220601.html'
    p=Parser()
    if htmlpath.exists():
        p.feed(htmlpath.read_text())
        if len(source)!=len(p.rows): raise ValueError('pinned CSV and HTML row counts disagree')
    else: p.rows=[None]*len(source)
    rows = []
    comparable=('date','class','instrument','start','end','waveband','detection','flags')
    for original,cells in zip(source,p.rows):
        if cells is not None and len(cells) != len(HEADERS):
            raise ValueError(f'expected {len(HEADERS)} columns, got {len(cells)}: {cells}')
        htmlrow = dict(zip(HEADERS,cells)) if cells is not None else None
        row={'date':original['Date'], 'class':original['GOES_class'], 'instrument':original['Instrument'],
             'start':original['Start_time'], 'end':original['End_time'], 'waveband':original['Wavelength'],
             'bic01':original['dBIC_0v1'], 'bic02':original['dBIC_0v2'], 'bic21':original['dBIC_2v1'],
             'detection':original['Detection'], 'p0':original['probability_m0'],
             'p1':original['probability_m1'], 'p2':original['probability_m2'],
             'period_s':original['period'], 'width':original['width'], 'flags':original['Flags'],
             'plot':htmlrow['plot'] if htmlrow else '', 'helioviewer':htmlrow['helioviewer'] if htmlrow else ''}
        if htmlrow:
            for key in comparable:
                if row[key] != htmlrow[key]: raise ValueError(f'CSV versus HTML mismatch for {key}: {row[key]} != {htmlrow[key]}')
            if row['period_s'] and htmlrow['period_s']:
                if abs(float(row['period_s'])-float(htmlrow['period_s']))>0.051:
                    raise ValueError('CSV versus HTML period mismatch')
            elif bool(row['period_s']) != bool(htmlrow['period_s']):
                raise ValueError('CSV versus HTML period missingness mismatch')
        start=dt.datetime.strptime(row['date']+row['start'],'%Y%m%d%H%M%S')
        end=dt.datetime.strptime(row['date']+row['end'],'%Y%m%d%H%M%S')
        if end < start: end+=dt.timedelta(days=1)
        row['duration_s']=str(int((end-start).total_seconds()))
        rows.append(row)
    with (HERE/'results/afino_catalogue.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=HEADERS+['duration_s']); w.writeheader(); w.writerows(rows)
    groups=collections.defaultdict(collections.Counter)
    for r in rows:
        if r['instrument']=='GOES' and r['waveband']=='1-8A' and '2011' <= r['date'][:4] <= '2018':
            groups[r['class'][:1]][r['detection']]+=1
    summary={'input':'pinned repository _data/afino_master_record.csv',
             'html_cross_check':('all rows match date, class, instrument, start, end, waveband, detection, flags and rounded period' if htmlpath.exists() else 'not performed; optional HTML snapshot absent'),
             'all_rows':len(rows), 'date_first':rows[0]['date'],'date_last':rows[-1]['date'],
             'instrument':dict(collections.Counter(r['instrument'] for r in rows)),
             'wavebands':dict(collections.Counter(r['waveband'] for r in rows)),
             'detections':dict(collections.Counter(r['detection'] for r in rows)),
             '2011_2018_goes_1_8_by_reported_class':{k:dict(v) for k,v in sorted(groups.items())}}
    (HERE/'results/catalogue_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    for r in rows:
        if r['date'].startswith('201102'):
            print(r['date'],r['start'],r['end'],r['class'],r['detection'],r['period_s'],r['duration_s'])

if __name__=='__main__': main()
