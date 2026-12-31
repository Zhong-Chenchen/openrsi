"""Compare all generated JSON fields between two completed local runs."""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("results.json", "step0025.json", "alarms.json", "reversibility.json",
         "tail-audit.json", "parameter-sensitivity.json", "observation-sensitivity.json",
         "baseline-summary.json", "timestep-summary.json")


def compare(a,b,path):
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),path
        for k in a:
            compare(a[k],b[k],path+"/"+str(k))
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):
            compare(x,y,path+"/"+str(i))
    elif isinstance(a,(int,float)) and not isinstance(a,bool):
        assert isinstance(b,(int,float)) and not isinstance(b,bool) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12), (path,a,b)
    else:
        assert a==b,(path,a,b)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--other",type=Path,required=True)
    args=parser.parse_args()
    for name in FILES:
        a=json.loads((ROOT/"results"/name).read_text())
        b=json.loads((args.other/"results"/name).read_text())
        compare(a,b,name)
        print("PASS complete recursive replay",name)
    print("PASS all fields and all numbers within rtol=1e-10, atol=1e-12")
