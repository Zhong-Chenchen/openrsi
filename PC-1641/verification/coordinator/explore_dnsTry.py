# Exploratory snapshot. Run one level above PC-1641. See log.md for interpretation.
from pathlib import Path
import math,json
for fn in ["base","fine60","halfdt"]:
 data=json.loads(Path("PC-1641/results/galerkin_tradeoff_"+fn+".json").read_text())
 w=data["window"]
 print(fn)
 for row in w["rows"]:
    lam=row["lambda"]
    sol=[]
    for mode in ("empirical","stationary","continuum"):
        if mode=="empirical":
            d0=w["D0_over_A"]; E=row["effective_e"]; ellS=row["ell_S"]
        elif mode=="stationary":
            d0=1-w["projected_full_export_over_A"]; E=row["e"]+d0-1; ellS=0
        else:
            d0=1; E=row["e"]; ellS=0
        T=row["r"]+row["c"]-d0-lam-2*ellS
        H=d0+lam
        # (T-2m)_+^2 <= H(E+7m)
        def ok(m):
             return H*(E+7*m)>=max(T-2*m,0)**2
        lo,hi=0,1
        for _ in range(80):
            if ok((lo+hi)/2): hi=(lo+hi)/2
            else: lo=(lo+hi)/2
        sol.append(round(hi,6))
    print(row["K"],sol, round(row["directional_max_over_A"],6),round(lam,5))
