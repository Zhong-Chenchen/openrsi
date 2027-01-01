#!/usr/bin/env python3
"""Download public arXiv inputs for a clean replay and record hashes."""
from __future__ import annotations
import hashlib, pathlib, tarfile, urllib.request, json

ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/downloaded'; RAW.mkdir(parents=True,exist_ok=True)
URLS={
 '2412.19665':'https://arxiv.org/e-print/2412.19665',
 '2411.02488':'https://arxiv.org/pdf/2411.02488',
 '1305.2447':'https://arxiv.org/pdf/1305.2447',
 '1305.2946':'https://arxiv.org/pdf/1305.2946',
 '2602.06116':'https://arxiv.org/pdf/2602.06116',
 '2603.07047':'https://arxiv.org/pdf/2603.07047',
 '2508.14304':'https://arxiv.org/pdf/2508.14304',
 'astro-ph-0610719':'https://arxiv.org/pdf/astro-ph/0610719',
 '2306.16683':'https://arxiv.org/e-print/2306.16683',
}
def sha(p):
 h=hashlib.sha256(); h.update(p.read_bytes()); return h.hexdigest()
def main():
 out=[]
 for key,url in URLS.items():
  p=RAW/(key+'.download')
  try:
   urllib.request.urlretrieve(url,p)
   row={'key':key,'url':url,'status':'ok','sha256':sha(p),'bytes':p.stat().st_size}
   if key=='2412.19665':
    with tarfile.open(p,'r:gz') as tf: tf.extractfile('cosmo.tex').read()
   if key=='2306.16683':
    with tarfile.open(p,'r:gz') as tf: tf.extractfile('ms.tex').read()
  except Exception as e:
   row={'key':key,'url':url,'status':'failed','error':repr(e)}
  out.append(row)
 (RAW/'download_manifest.json').write_text(json.dumps(out,indent=2))
 print(json.dumps(out,indent=2))
if __name__=='__main__': main()
