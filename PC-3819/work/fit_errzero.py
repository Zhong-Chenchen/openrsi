import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])];args=([r['z'] for r in q],[r['logFHbeta'] for r in q],[0 for r in q],[r['tau'] for r in q]);
print(b.fit_rl(*args,[r['sig_logtau_sym'] for r in q],om_free=True,pivot=42));
