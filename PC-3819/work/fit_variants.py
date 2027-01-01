import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])]
args=([r['z'] for r in q],[r['logFHbeta'] for r in q],[r['sig_logFHbeta'] for r in q],[r['tau'] for r in q])
for label,st in [('zero',[0]*len(q)),('sym',[r['sig_logtau_sym'] for r in q]),('dir',[r['sig_logtau_sym'] for r in q])]:
 kw={} if label!='dir' else {'tau_lo':[r['tau_lo'] for r in q],'tau_hi':[r['tau_hi'] for r in q]}
 print(label,b.fit_rl(*args,st,om_free=True,pivot=42,**kw))
