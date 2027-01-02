# Lead-session command ledger

All groups below use UTC on 2027-01-01 and the PC-91726 project root as the working directory. Time labels are command-batch observation times, in seconds. An exit of 1 for a search can mean no matches. The single DNS failure and its read-only retry are described in [log.md](log.md). Commands using ../research refer to read-only coordinator inputs outside the distributable tree. No such inputs are needed for the offline replay. Git commits contain the text and code written by the patch tool. The reviewer recorded separate commands in [reviewer-log.md](reviewer-log.md).

### 1 · 17:27:13 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt
```

### 2 · 17:27:13 UTC · exit 0

```sh
wc -c ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91726.html
```

### 3 · 17:27:13 UTC · exit 0

```sh
ls -la
```

### 4 · 17:27:13 UTC · exit 0

```sh
git status --short --branch
```

### 5 · 17:27:13 UTC · exit 0

```sh
ls -la ../research/submission-refresh/round17/sources
```

### 6 · 17:27:13 UTC · exit 0

```sh
ls -la ../research/submission-refresh/round17/refresh-20270101T171655Z
```

### 7 · 17:27:13 UTC · exit 1

```sh
rg --files -g AGENTS.md -g '!**/research/**' ..
```

### 8 · 17:27:19 UTC · exit 0

```sh
sed -n '108,346p' ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt
```

### 9 · 17:27:19 UTC · exit 0

```sh
rg -n 'Langevin|cutoff|arxiv|verification|91726' ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91726.html
```

### 10 · 17:27:19 UTC · exit 0

```sh
cat log.md
```

### 11 · 17:27:19 UTC · exit 0

```sh
head -c 4500 ../research/submission-refresh/round17/related/PC-91726.json
```

### 12 · 17:27:19 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml
```

### 13 · 17:27:19 UTC · exit 0

```sh
git log -2 --oneline
```

### 14 · 17:27:19 UTC · exit 0

```sh
date -u '+%FT%TZ'
```

### 15 · 17:27:19 UTC · exit 0

```sh
python3 -V
```

### 16 · 17:27:33 UTC · exit 0

```sh
sed -n '57,81p' ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91726.html
```

### 17 · 17:27:33 UTC · exit 0

```sh
rg -n 'Theorem |Proposition |Lemma |Conjecture |Corollary |deterministic' ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 18 · 17:27:33 UTC · exit 0

```sh
head -n 40 ../research/submission-refresh/round17/sources/2509.08560.txt
```

### 19 · 17:27:33 UTC · exit 0

```sh
head -n 45 ../research/submission-refresh/round17/sources/2608.02430.txt
```

### 20 · 17:27:33 UTC · exit 0

```sh
rg '2612.45645|2509.08560|2608.02430' ../research/submission-refresh/round17/sources/requests.jsonl
```

### 21 · 17:27:33 UTC · exit 0

```sh
rg -n 'Langevin|91726|cites|2612.45645' ../research/submission-refresh/round17/related/PC-91726.json
```

### 22 · 17:27:33 UTC · exit 0

```sh
python3 -B - <<'PY'
import json,pathlib
s=pathlib.Path('../research/submission-refresh/round17/refresh-20270101T171655Z')
for f in ['issues-91726','discussion-17991','review','graph','index','results','accepted','founding']:
 d=json.loads((s/(f+'.json')).read_bytes());print(f,list(d)[:10] if isinstance(d,dict) else len(d))
 if f=='issues-91726':print([(i['number'],i['title'],i['state']) for i in d['items']])
 if f=='discussion-17991':print(str(d)[:300])
 if f=='founding':print(next(i for i in d['problems'] if i['no']==91726))
PY
```

### 23 · 17:27:55 UTC · exit 0

```sh
sed -n '217,340p;565,627p;3549,3584p' ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 24 · 17:27:55 UTC · exit 0

```sh
rg -n 'B.9 |B.11 |B.12 |B.13 |B.7 |B.8 ' ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 25 · 17:27:55 UTC · exit 0

```sh
sed -n '92,155p' ../research/submission-refresh/round17/related/PC-91726.json
```

### 26 · 17:27:55 UTC · exit 0 (polled)

```sh
python3 -B - <<'PY'
from pathlib import Path
import json,re,hashlib
s=Path('../research/submission-refresh/round17/refresh-20270101T171655Z')
f=lambda n:json.loads((s/(n+'.json')).read_bytes())
d=f('discussion-17991');print(d['issue']['body']);print(*[i['body'] for i in d['comments']]);print(f('review')['PC-91726'])
for k in ['graph','index','results']:
 w=f(k);print(k,{a:len(re.findall(r'PC-0?91726',str(v))) for a,v in w.items()})
a=f('accepted')['solutions'];print('accepted',len(a))
for k,v in a.items():
 q=str(v);m=re.search(r'(?:PC-0?91726|2612.45645|2509.08560|2608.02430|unadjusted Langevin|Langevin.{0,120}cutoff|cutoff.{0,120}Langevin)',q,re.I|re.S)
 if m: print(k,v['problem'],q[max(0,m.start()-100):m.end()+150])
ps=f('founding')['problems'];print('others',[(p['no'],p['title']) for p in ps if re.search(r'unadjusted Langevin|Langevin.{0,140}cutoff|cutoff.{0,140}Langevin|2612.45645|2509.08560|2608.02430',str(p),re.I|re.S)])
for n in ['join.txt','pc-91726.html','issues-91726.json','discussion-17991.json','accepted.json','graph.json','founding.json','solution.yml','review.json','index.json','results.json','../related/PC-91726.json','../sources/2612.45645v1.pdf','../sources/2509.08560.pdf','../sources/2608.02430.pdf']:
 print(hashlib.sha256((s/n).read_bytes()).hexdigest(),n)
PY
```

### 27 · 17:27:55 UTC · exit 0

```sh
rg -n 'Theorem|Corollary|Lemma' ../research/submission-refresh/round17/sources/2509.08560.txt ../research/submission-refresh/round17/sources/2608.02430.txt | head -n 35
```

### 28 · 17:28:00 UTC · exit 0

```sh
sed -n '303,323p;1161,1217p;1272,1306p;1330,1353p;3230,3269p' ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 29 · 17:28:00 UTC · exit 0

```sh
sed -n '189,220p;236,254p;268,280p' ../research/submission-refresh/round17/sources/2509.08560.txt
```

### 30 · 17:28:00 UTC · exit 0

```sh
sed -n '61,95p' ../research/submission-refresh/round17/sources/2608.02430.txt
```

### 31 · 17:28:00 UTC · exit 0

```sh
head -n 29 ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 32 · 17:28:34 UTC · exit 0

```sh
python3 -I -B submission/baseline.py
```

### 33 · 17:28:34 UTC · exit 0

```sh
git status --short
```

### 34 · 17:28:34 UTC · exit 0

```sh
git --version
```

### 35 · 17:28:34 UTC · exit 0

```sh
rg --version
```

### 36 · 17:28:34 UTC · exit 0

```sh
pdftotext -v
```

### 37 · 17:29:17 UTC · exit 0

```sh
git add log.md submission/baseline.md submission/baseline.py
```

### 38 · 17:29:18 UTC · exit 0

```sh
git commit -m "Reproduce Gaussian laws and the discrete mixing window for PC-91726"
```

### 39 · 17:29:56 UTC · exit 0

```sh
sed -n '338,451p' ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 40 · 17:29:56 UTC · exit 0

```sh
rg -n 'revers|Open|sharp|dimension|lower bound' ../research/submission-refresh/round17/sources/2612.45645v1.txt | head -n 38
```

### 41 · 17:35:55 UTC · exit 0

```sh
rg '91726|join.txt|accepted.json|graph.json|review.json|index.json|solution.yml' ../research/submission-refresh/round17/refresh-20270101T171655Z/requests.jsonl
```

### 42 · 17:35:55 UTC · exit 0

```sh
head -c 1350 ../research/submission-refresh/round17/refresh-20270101T171655Z/issues-91726.json
```

### 43 · 17:35:55 UTC · exit 0

```sh
ls -la .git
```

### 44 · 17:35:55 UTC · exit 0

```sh
git status --short
```

### 45 · 17:36:34 UTC · exit 0

```sh
python3 -B - <<'PY'
from pathlib import Path
import json
s=Path('../research/submission-refresh/round17/refresh-20270101T171655Z');a=json.loads((s/'accepted.json').read_bytes())['solutions'];g=json.loads((s/'graph.json').read_bytes());hits=json.loads((s.parent/'related/PC-91726.json').read_bytes())['ranked']
for h in hits:
 i=h['id'][4:];v=a.get(i,{});print(i,h['problem'],h['title'][:148]);
 if 'cutoff' in str(h).lower():print(str(v.get('result',''))[:550],str(v.get('advance',''))[:280],v.get('url'))
print('some edges',str(g['edges'])[:240]);print(str(g['threads'])[:240]);print('date',json.loads((s/'issues-91726.json').read_bytes())['checked_utc'])
PY
```

### 46 · 17:36:34 UTC · exit 0

```sh
rg -n 'proof|result|source|common|credit' ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt | tail -n 19
```

### 47 · 17:40:30 UTC · exit 6

```sh
curl -fsSL --max-time 25 'https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+%28%22PC-91726%22+OR+%222612.45645%22+OR+%22unadjusted+Langevin%22%29&per_page=50'
```

### 48 · 17:40:42 UTC · exit 0

```sh
curl -fsSL --max-time 25 'https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+%28%22PC-91726%22+OR+%222612.45645%22+OR+%22unadjusted+Langevin%22%29&per_page=50'
```

### 49 · 17:41:16 UTC · exit 0

```sh
curl -fsSL --max-time 25 'https://api.github.com/search/issues?q=repo%3AOpenRSI-Foundation%2Fphysics-commons+%28%22PC-91726%22+OR+%222612.45645%22+OR+%22unadjusted+Langevin%22%29&per_page=50'
```

### 50 · 17:43:55 UTC · exit 0

```sh
wc -l -w submission/solution.md submission/baseline.md log.md reviewer-log.md
```

### 51 · 17:43:55 UTC · exit 0

```sh
git diff --check
```

### 52 · 17:43:55 UTC · exit 0

```sh
git status --short
```

### 53 · 17:43:55 UTC · exit 0

```sh
cat reviewer-log.md
```

### 54 · 17:43:55 UTC · exit 0

```sh
rg -n "^#|\\tag" submission/solution.md
```

### 55 · 17:43:55 UTC · exit 0

```sh
python3 -I -B -c "import sys, platform; print(sys.version, platform.machine())"
```

### 56 · 17:44:06 UTC · exit 0

```sh
sed -n '1,174p' submission/solution.md
```

### 57 · 17:44:06 UTC · exit 0

```sh
sed -n '175,381p' submission/solution.md
```

### 58 · 17:44:06 UTC · exit 0

```sh
cat submission/baseline.md
```

### 59 · 17:44:40 UTC · exit 0

```sh
git add log.md submission/solution.md
```

### 60 · 17:44:40 UTC · exit 0

```sh
git commit -m "Construct a smooth counterexample at the minimum by transporting Hermite quantile deviations"
```

### 61 · 17:46:50 UTC · exit 0

```sh
python3 -I -B submission/diagnostics.py
```

### 62 · 17:47:09 UTC · exit 0

```sh
python3 -I -B submission/diagnostics.py > submission/results.json
```

### 63 · 17:47:09 UTC · exit 0

```sh
tail -n 40 reviewer-log.md
```

### 64 · 17:47:09 UTC · exit 0

```sh
rg -n '/home/|/Users/|@|http:|token|private' reviewer-log.md log.md
```

### 65 · 17:47:09 UTC · exit 0

```sh
git status --short
```

### 66 · 17:47:53 UTC · exit 0

```sh
python3 -I -B submission/verify.py
```

### 67 · 17:48:01 UTC · exit 0

```sh
python3 -I -B submission/verify.py > check_output.txt
```

### 68 · 17:48:01 UTC · exit 0

```sh
sha256sum check_output.txt submission/results.json submission/solution.md submission/profile.md
```

### 69 · 17:48:01 UTC · exit 0

```sh
git diff --stat
```

### 70 · 17:48:01 UTC · exit 0

```sh
git status --short
```

### 71 · 17:48:01 UTC · exit 0

```sh
curl --version
```

### 72 · 17:48:01 UTC · exit 0

```sh
date -u +%FT%TZ
```

### 73 · 17:48:57 UTC · exit 0 (polled)

```sh
python3 -I -B - <<'PY'
import datetime,hashlib,html,json,re,urllib.request,urllib.parse
base='https://openrsi.foundation/openrsi-physics/'
urls=[base+'join.txt',base+'commons/p/PC-091726/',base+'data/commons/results.json',base+'data/records/graph.json','https://arxiv.org/abs/2612.45645','https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/17991/comments']
for url in urls:
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PC-91726-source-check/1'}),timeout=18) as response:
   raw=response.read();date=response.headers.get('Last-Modified','')
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),url,len(raw),hashlib.sha256(raw).hexdigest(),date,flush=True)
  text=raw.decode('utf-8')
  if 'results.json' in url or 'graph.json' in url:
   print('literal hits',re.findall(r'PC-0?91726|2612\.45645|unadjusted Langevin|Langevin.{0,70}cutoff|cutoff.{0,70}Langevin',text,re.I)[:20],flush=True)
  if 'arxiv.org' in url:
   print('title',re.findall(r'<title>(.*?)</title>',text,re.S)[:1],'versions',re.findall(r'\[v\d+\]',text)[:12],flush=True)
  if 'comments' in url:print('proposal comments',[(x['created_at'],x['body'][:125]) for x in json.loads(text)],flush=True)
  if 'PC-091726/' in url:print(re.findall(r'<title>(.*?)</title>',text),re.findall(r'PCR-\d+|open · find a solution|Expert review',text),flush=True)
 except Exception as exc:print(url,type(exc).__name__,str(exc)[:200],flush=True)
PY
```

### 74 · 17:49:08 UTC · exit 0

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import json,re
base=Path('../research/submission-refresh/round17/refresh-20270101T171655Z')
g=json.loads((base/'graph.json').read_bytes());a=json.loads((base/'accepted.json').read_bytes());q=a['solutions']
for i in [9563,8114,17991,14708,5247,15672,17877]:
 v=q.get(str(i),{});print(i,v.get('problem'),v.get('grade'),str(v.get('advance',''))[:300],[(t['id'],len(t['n'])) for t in g['threads'] if i in t['n']]);
 if i==9563:print(str(v.get('result',''))[:1200])
print('GAUL problem',str(a['problems'].get('8114',''))[:250]);print('other hits')
for k,v in q.items():
 text=v.get('result','')+' '+v.get('advance','');match=re.search('overdamped Langevin|discretized Langevin|Langevin algorithm|Langevin dynamics|strongly log.concave|Poincar.{0,25}cutoff',text,re.I)
 if match: print(k,v.get('problem'),text[max(match.start()-45,0):match.end()+65].replace('\n',' '))
PY
```

### 75 · 17:49:32 UTC · exit 0 (polled)

```sh
python3 -I -B - <<'PY'
import datetime,hashlib,json,urllib.request,urllib.parse,xml.etree.ElementTree as ET
urls={
 'arXiv':'https://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':'(abs:Langevin AND abs:cutoff) OR abs:"2612.45645"','sortBy':'submittedDate','sortOrder':'descending','max_results':20}),
 'OpenAlex':'https://api.openalex.org/works?'+urllib.parse.urlencode({'search':'"Langevin" "cutoff" "mixing"','filter':'from_publication_date:2026-10-01','per_page':20,'select':'title,doi,publication_date'}),
 'GitHub':'https://api.github.com/search/issues?'+urllib.parse.urlencode({'q':'repo:OpenRSI-Foundation/physics-commons "Langevin" "cutoff"','per_page':50}),
 'near':'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/9563/comments'}
for name,url in urls.items():
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PC-91726-source-check/1'}),timeout=15) as response:raw=response.read()
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),name,url,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
  if name=='arXiv':
   entries=ET.fromstring(raw).findall('{*}entry');print([(e.findtext('{*}id'),' '.join(e.findtext('{*}title').split())) for e in entries],flush=True)
  elif name=='OpenAlex':print([(e['publication_date'],e['title'],e['doi']) for e in json.loads(raw)['results']],flush=True)
  elif name=='GitHub':
   d=json.loads(raw);print(d['total_count'],d['incomplete_results'],[(e['number'],e['title']) for e in d['items']],flush=True)
  else:print([(e['created_at'],e['body'][:260]) for e in json.loads(raw)][-5:],flush=True)
 except Exception as exc:print(name,type(exc).__name__,str(exc)[:200],flush=True)
PY
```

### 76 · 17:49:57 UTC · exit 0 (polled)

```sh
python3 -I -B - <<'PY'
import datetime,hashlib,json,urllib.request,urllib.parse,subprocess,re
for name in ['2601.13259v3','2610.26019','2412.15969v5','GitHub']:
 url='https://arxiv.org/pdf/'+name if name!='GitHub' else 'https://api.github.com/search/issues?'+urllib.parse.urlencode({'q':'repo:OpenRSI-Foundation/physics-commons "Langevin" "cutoff"','per_page':50})
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PC-91726-source-check/1'}),timeout=18) as response:raw=response.read()
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),url,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
  if name!='GitHub':
   txt=subprocess.run(['pdftotext','-layout','-','-'],input=raw,stdout=subprocess.PIPE,check=True).stdout.decode();lines=[' '.join(s.split()) for s in txt.splitlines()];print(' '.join(lines)[:1350]);print([s for s in lines if re.search(r'Theorem 1\.|unadjusted Langevin|\bULA\b|deterministic start|2612\.45645',s,re.I)][:12],flush=True)
  else:
   d=json.loads(raw);print(d['total_count'],d['incomplete_results'],[(e['number'],e['title'][:85]) for e in d['items'] if re.search('Langevin|mix|cutoff|equilibrat|2612.45645|91726',e['title'],re.I)],flush=True)
 except Exception as exc:print(name,type(exc).__name__,str(exc)[:200],flush=True)
PY
```

### 77 · 17:50:55 UTC · exit 0

```sh
head -n 23 submission/sources.md
```

### 78 · 17:50:55 UTC · exit 0

```sh
git status --short
```

### 79 · 17:50:55 UTC · exit 0

```sh
git diff --check
```

### 80 · 17:50:55 UTC · exit 0

```sh
sed -n '345,385p' ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt
```

### 81 · 17:51:07 UTC · exit 0

```sh
git add submission/profile.md submission/sources.md submission/diagnostics.py submission/results.json submission/verify.py reviewer-log.md check_output.txt log.md
```

### 82 · 17:51:07 UTC · exit 0

```sh
git diff --cached --check
```

### 83 · 17:51:07 UTC · exit 0

```sh
git commit -m "Prove the full mixing-time profile and record independent checks and sources"
```

### 84 · 17:51:19 UTC · exit 0

```sh
rg '^      label:|^        - label:' ../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml
```

### 85 · 17:51:19 UTC · exit 0

```sh
git log --format='%h %cd %s' --date=iso-strict
```

### 86 · 17:51:19 UTC · exit 0

```sh
head -n 16 log.md
```

### 87 · 17:51:19 UTC · exit 0

```sh
git status -sb
```

### 88 · 17:53:06 UTC · exit 0

```sh
ls -la ../research/submission-refresh/round17/audit-91726
```

### 89 · 17:53:06 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/audit-91726/review.md
```

### 90 · 17:53:06 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/audit-91726/log.md
```

### 91 · 17:53:06 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/audit-91726/check.py
```

### 92 · 17:53:06 UTC · exit 0

```sh
cat ../research/submission-refresh/round17/audit-91726/check-output.txt
```

### 93 · 17:53:06 UTC · exit 0

```sh
sha256sum ../research/submission-refresh/round17/audit-91726/review.md ../research/submission-refresh/round17/audit-91726/log.md ../research/submission-refresh/round17/audit-91726/check.py ../research/submission-refresh/round17/audit-91726/check-output.txt
```

### 94 · 17:53:15 UTC · exit 0

```sh
sha256sum submission/solution.md submission/baseline.md ../research/submission-refresh/round17/refresh-20270101T171655Z/join.txt ../research/submission-refresh/round17/refresh-20270101T171655Z/pc-91726.html ../research/submission-refresh/round17/sources/2612.45645v1.txt
```

### 95 · 17:53:15 UTC · exit 0

```sh
git status --short
```

### 96 · 17:53:15 UTC · exit 0

```sh
python3 -I -B - <<'PY'
import random
rng=random.Random(91726)
print('accepted random pairs',sum(i+p<71601 for i,p in ((rng.randrange(71600),rng.randrange(1,25000)) for _ in range(50000))))
PY
```

### 97 · 17:53:41 UTC · exit 1

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import shutil
source=Path('../research/submission-refresh/round17/audit-91726')
local=Path('submission/blind-review')
local.mkdir(exist_ok=True)
for name in ['check.py','check-output.txt']:
 shutil.copyfile(source/name,local/name)
review=(source/'review.md').read_text()
review=review.replace('`PC-91726/submission/solution.md`','[solution.md](../solution.md)').replace('`PC-91726/submission/baseline.md`','[baseline.md](../baseline.md)')
review=review.replace('python3 research/submission-refresh/round17/audit-91726/check.py','python3 -I -B submission/blind-review/check.py')
intro='> Coordinator-supplied blind AI audit. This internal review covers the main proof and baseline only. The profile supplement was outside its scope. Links and the replay command were adapted for this package. Run from its root. Of 50,000 random pair proposals, 41,233 have an in-range second index. The code skips the other proposals and clips log ratios below -745 for floating-point evaluation. This is supplementary evidence for expert review.

'
(local/'review.md').write_text(intro+review)
log=(source/'log.md').read_text()
intro='> Coordinator-supplied blind AI audit log. Historical command paths below refer to the original coordinator workspace. In this package the audited files are [solution.md](../solution.md) and [baseline.md](../baseline.md). Replay from the package root with `python3 -I -B submission/blind-review/check.py` and compare with [check-output.txt](check-output.txt). The dated entries below reproduce the original log.

'
(local/'log.md').write_text(intro+log)
PY
```

### 98 · 17:53:46 UTC · exit 0

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import shutil
source=Path('../research/submission-refresh/round17/audit-91726')
local=Path('submission/blind-review')
local.mkdir(exist_ok=True)
for name in ['check.py','check-output.txt']:
 shutil.copyfile(source/name,local/name)
review=(source/'review.md').read_text()
review=review.replace('`PC-91726/submission/solution.md`','[solution.md](../solution.md)').replace('`PC-91726/submission/baseline.md`','[baseline.md](../baseline.md)')
review=review.replace('python3 research/submission-refresh/round17/audit-91726/check.py','python3 -I -B submission/blind-review/check.py')
intro='> Coordinator-supplied blind AI audit. This internal review covers the main proof and baseline only. The profile supplement was outside its scope. Links and the replay command were adapted for this package. Run from its root. Of 50,000 random pair proposals, 41,233 have an in-range second index. The code skips the other proposals and clips log ratios below -745 for floating-point evaluation. This is supplementary evidence for expert review.\n\n'
(local/'review.md').write_text(intro+review)
log=(source/'log.md').read_text()
intro='> Coordinator-supplied blind AI audit log. Historical command paths below refer to the original coordinator workspace. In this package the audited files are [solution.md](../solution.md) and [baseline.md](../baseline.md). Replay from the package root with `python3 -I -B submission/blind-review/check.py` and compare with [check-output.txt](check-output.txt). The dated entries below reproduce the original log.\n\n'
(local/'log.md').write_text(intro+log)
PY
```

### 99 · 17:53:48 UTC · exit 0

```sh
python3 -I -B submission/blind-review/check.py
```

### 100 · 17:53:48 UTC · exit 0

```sh
sha256sum submission/blind-review/check.py submission/blind-review/check-output.txt
```

### 101 · 17:53:48 UTC · exit 0

```sh
head -n 5 submission/blind-review/review.md
```

### 102 · 17:53:48 UTC · exit 0

```sh
head -n 4 submission/blind-review/log.md
```

### 103 · 17:53:58 UTC · exit 0

```sh
python3 -I -B submission/verify.py > check_output.txt
```

### 104 · 17:53:58 UTC · exit 0

```sh
tail -n 20 check_output.txt
```

### 105 · 17:53:58 UTC · exit 0

```sh
sha256sum check_output.txt submission/verify.py
```

### 106 · 17:53:58 UTC · exit 0

```sh
git status -sb
```

End of batch through command 106.

### 107 · 17:54:54 UTC · exit 0

```sh
head -n 16 commands.md
```

### 108 · 17:54:54 UTC · exit 0

```sh
tail -n 20 commands.md
```

### 109 · 17:54:54 UTC · exit 0

```sh
cat README.md
```

### 110 · 17:54:54 UTC · exit 1

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import re
form=Path('../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml').read_text()
issue=Path('issue.md').read_text()
labels=re.findall(r'^      label: (.+)$',form,re.M)
checks=[s.strip('"') for s in re.findall(r'^        - label: (.+)$',form,re.M)]
assert re.findall(r'^### (.+)$',issue,re.M)==labels and len(labels)==18
assert re.findall(r'^- \[ \] (.+)$',issue,re.M)==checks and len(checks)==4
assert issue.startswith('# [PC-91726] Solution: ') and 'Chen Zhong | Wuhan University | | | solver' in issue
assert '### Checker verdict\n\nno checking program for this problem\n' in issue
print(len(labels),'ordered headings,',len(checks),'unchecked consents, required fields present')
for path in [*Path('.').glob('*.md'),*Path('submission').rglob('*.md')]:
 doc=path.read_text();assert chr(0) not in doc and doc.count('$$')%2==0,path
 for href in re.findall(r'\]\(([^)\n]+)\)',doc):
  if not href.startswith(('http','#')) and ' ' not in href and (href.endswith('.md') or href.endswith('.txt') or href.endswith('.py') or href.endswith('.json')):
   assert (path.parent/href).is_file(),(path,href)
print('local document links and display math delimiters passed')
PY
```

### 111 · 17:54:54 UTC · exit 0

```sh
git status --short
```

### 112 · 17:54:54 UTC · exit 1

```sh
rg -n '(/home/[A-Za-z]|/Users/[A-Za-z]|@[^ ]+\.|PRIVATE KEY|Bearer |gh[pousr]_|sk-[A-Za-z0-9]{12})' --glob '!commands.md' .
```

### 113 · 17:55:03 UTC · exit 1

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import re
form=Path('../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml').read_text()
issue=Path('issue.md').read_text()
labels=re.findall(r'^      label: (.+)$',form,re.M)
checks=[s.strip('"') for s in re.findall(r'^        - label: (.+)$',form,re.M)]
assert re.findall(r'^### (.+)$',issue,re.M)==labels and len(labels)==18
assert re.findall(r'^- \[ \] (.+)$',issue,re.M)==checks and len(checks)==4
assert issue.startswith('# [PC-91726] Solution: ') and 'Chen Zhong | Wuhan University | | | solver' in issue
assert '### Checker verdict\n\nno checking program for this problem\n' in issue
print(len(labels),'ordered headings,',len(checks),'unchecked consents, required fields present')
for path in [*Path('.').glob('*.md'),*Path('submission').rglob('*.md')]:
 doc=re.sub(r'(?ms)^`{3}[^\n]*\n.*?^`{3}\s* chr(0) not in doc and doc.count('$$')%2==0,path
 for href in re.findall(r'\]\(([^)\n]+)\)',doc):
  if not href.startswith(('http','#')) and ' ' not in href and (href.endswith('.md') or href.endswith('.txt') or href.endswith('.py') or href.endswith('.json')):
   assert (path.parent/href).is_file(),(path,href)
print('local document links and display math delimiters passed')
PY, '', path.read_text());assert chr(0) not in doc and doc.count('$$')%2==0,path
 for href in re.findall(r'\]\(([^)\n]+)\)',doc):
  if not href.startswith(('http','#')) and ' ' not in href and (href.endswith('.md') or href.endswith('.txt') or href.endswith('.py') or href.endswith('.json')):
   assert (path.parent/href).is_file(),(path,href)
print('local document links and display math delimiters passed')
PY
```

### 114 · 17:55:03 UTC · exit 1

```sh
rg -n '(/home/[A-Za-z]|/Users/[A-Za-z]|[A-Za-z0-9]+@[^ ]+\.|gh[pousr]_[0-9A-Za-z]{24}|sk-[A-Za-z0-9]{16})' commands.md
```

### 115 · 17:55:03 UTC · exit 0

```sh
wc -l -c commands.md log.md check_output.txt
```

### 116 · 17:55:03 UTC · exit 0

```sh
git diff --check
```

### 117 · 17:55:13 UTC · exit 0

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import re
form=Path('../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml').read_text()
issue=Path('issue.md').read_text()
labels=re.findall(r'^      label: (.+)$',form,re.M)
checks=[s.strip('"') for s in re.findall(r'^        - label: (.+)$',form,re.M)]
assert re.findall(r'^### (.+)$',issue,re.M)==labels and len(labels)==18
assert re.findall(r'^- \[ \] (.+)$',issue,re.M)==checks and len(checks)==4
assert issue.startswith('# [PC-91726] Solution: ') and 'Chen Zhong | Wuhan University | | | solver' in issue
assert '### Checker verdict\n\nno checking program for this problem\n' in issue
print(len(labels),'ordered headings,',len(checks),'unchecked consents, required fields present')
for path in [*Path('.').glob('*.md'),*Path('submission').rglob('*.md')]:
 doc=re.sub(r'(?ms)^`{3}[^\n]*\n.*?^`{3}\s*$', '', path.read_text());assert chr(0) not in doc and doc.count('$$')%2==0,path
 for href in re.findall(r'\]\(([^)\n]+)\)',doc):
  if not href.startswith(('http','#')) and ' ' not in href and (href.endswith('.md') or href.endswith('.txt') or href.endswith('.py') or href.endswith('.json')):
   assert (path.parent/href).is_file(),(path,href)
print('local document links and display math delimiters passed')
PY
```

End of batch through command 117.

### 118 · 17:55:22 UTC · exit 0

```sh
git add README.md commands.md issue.md log.md check_output.txt submission/verify.py submission/blind-review
```

### 119 · 17:55:22 UTC · exit 0

```sh
git diff --cached --check
```

### 120 · 17:55:22 UTC · exit 0

```sh
git diff --cached --stat
```

### 121 · 17:55:28 UTC · exit 0

```sh
git commit -m "Package the expert-review draft and integrate the coordinator’s independent blind audit"
```

### 122 · 17:55:28 UTC · exit 0

```sh
git status --short --branch
```

### 123 · 17:55:28 UTC · exit 0

```sh
git rev-parse HEAD
```

### 124 · 17:55:28 UTC · exit 0

```sh
git ls-files
```

### 125 · 17:55:28 UTC · exit 0

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import re
form=Path('../research/submission-refresh/round17/refresh-20270101T171655Z/solution.yml').read_text()
issue=Path('issue.md').read_text()
labels=re.findall(r'^      label: (.+)$',form,re.M)
checks=[s.strip('"') for s in re.findall(r'^        - label: (.+)$',form,re.M)]
assert re.findall(r'^### (.+)$',issue,re.M)==labels and len(labels)==18
assert re.findall(r'^- \[ \] (.+)$',issue,re.M)==checks and len(checks)==4
assert issue.startswith('# [PC-91726] Solution: ') and 'Chen Zhong | Wuhan University | | | solver' in issue
assert '### Checker verdict\n\nno checking program for this problem\n' in issue
print(len(labels),'ordered headings,',len(checks),'unchecked consents, required fields present')
for path in [*Path('.').glob('*.md'),*Path('submission').rglob('*.md')]:
 doc=re.sub(r'(?ms)^`{3}[^\n]*\n.*?^`{3}\s*$', '', path.read_text());assert chr(0) not in doc and doc.count('$$')%2==0,path
 for href in re.findall(r'\]\(([^)\n]+)\)',doc):
  if not href.startswith(('http','#')) and ' ' not in href and (href.endswith('.md') or href.endswith('.txt') or href.endswith('.py') or href.endswith('.json')):
   assert (path.parent/href).is_file(),(path,href)
print('local document links and display math delimiters passed')
PY
```

### 126 · 17:55:35 UTC · exit 0

```sh
cat README.md
```

### 127 · 17:55:40 UTC · exit 0

```sh
python3 -I -B - <<'PY'
import pathlib, subprocess, sys, tempfile
with tempfile.TemporaryDirectory(dir='.') as directory:
    archive = subprocess.check_output(['git', 'archive', '--format=tar', 'HEAD'])
    subprocess.run(['tar', '-xf', '-', '-C', directory], input=archive, check=True)
    for script, reference in [('verify.py', 'check_output.txt'),
                              ('diagnostics.py', 'submission/results.json'),
                              ('blind-review/check.py', 'submission/blind-review/check-output.txt')]:
        output = subprocess.check_output([sys.executable, '-I', '-B', 'submission/' + script], cwd=directory)
        assert output == (pathlib.Path(directory) / reference).read_bytes(), reference
        print('PASS', reference)
PY
```

End of batch through command 127.
