import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])];
for sf,st in [(0,[0]*len(q)),(0,[r['sig_logtau_sym'] for r in q]),([r['sig_logFHbeta'] for r in q],[0]*len(q))]:
 print(b.fit_rl([r['z'] for r in q],[r['logFHbeta'] for r in q],sf,[r['tau'] for r in q],st,om_free=True,pivot=42))
