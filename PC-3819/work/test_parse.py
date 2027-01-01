import re
p='PC-3819/work/source_extract/2112/main.tex'
for i,l in enumerate(open(p),1):
    if '&' not in l or '\\' not in l: continue
    s=l.strip()
    if s.startswith(('\\','&','%')): continue
    parts=[x.strip() for x in s.split('&')]
    if len(parts)>=8:
      print(i,len(parts),parts[:2],parts[3:])
