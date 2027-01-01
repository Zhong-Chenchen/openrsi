import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();
for key,f,sf,p in [('H','logFHbeta','sig_logFHbeta',42),('O','logFOIII','sig_logFOIII',42)]:
 q=[r for r in D if np.isfinite(r[f])]; args=([r['z'] for r in q],[r[f] for r in q],[r[sf] for r in q],[r['tau'] for r in q],[r['sig_logtau_sym'] for r in q]);
 print(key,'rev',b.fit_rl(*args,om_free=True,pivot=p,tau_lo=[r['tau_hi'] for r in q],tau_hi=[r['tau_lo'] for r in q]))
