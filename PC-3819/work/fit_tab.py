import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])];
# emulate by logF replaced to match tab L at Om=.3 H0=72, then free Om has no effect
lf=np.array([r['logLHbeta_tab'] for r in q])-np.array([b.log_lum_from_flux(r['z'],0,.3,0,72) for r in q]);
print(b.fit_rl([r['z'] for r in q],lf,[r['sig_logFHbeta'] for r in q],[r['tau'] for r in q],[r['sig_logtau_sym'] for r in q],om_free=False,pivot=42));
