# Exploratory snapshot. Run one level above PC-1641. See log.md for interpretation.
from pathlib import Path
import numpy as np
import json
for name in ['base','fine60','halfdt']:
    data=json.loads(Path("PC-1641/results/galerkin_tradeoff_"+name+".json").read_text())
    w=data["window"]
    diag=np.load("PC-1641/.private/dns/"+name+"_diag.npz")
    table=diag["table"][diag["t"]>=100,-12:,:,0]
    mean=(table[1:-1].sum(0)+(table[0]+table[-1])/2)/(len(table)-1)
    for row,B,S in zip(w["rows"],mean[:,3],mean[:,5]):
        lam=row["lambda"]
        c,r=row["c"],row["r"]
        d=row["e"]/2+c+r-1
        a=4*data["parameters"]["alpha"]/w["A"]
        H=w["D0_over_A"]+lam-a*(w["fourth_moment"]+B)
        T=c+r-2*row["ell_S"]-2*a*S
        W=1+2*d-3*row["ell_B"]-lam-2*a*B
        lo,hi=0,1
        for _ in range(70):
            m=(lo+hi)/2
            if H*(W+3*m)>=max(T-2*m,0)**2 and W+3*m>=0:
                hi=m
            else:
                lo=m
        print(name,row["K"],round(hi,8),round(row["directional_max_over_A"],6))
