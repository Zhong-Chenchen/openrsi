"""Score protocol C initial/trained common readouts on locked native labels."""
import argparse,json
from pathlib import Path
import numpy as np
from contrasts import SIZES,bins,bin_results,by_formula,longitudinal,decomposition,integrated
from score import Panel,manifest,write_csv

VERSIONS=('initial','trained')
def run(task):
 lock=Path('evidence/estimates')/f'{task}-basis-lock.json'
 expected=manifest(task,VERSIONS)
 if json.loads(lock.read_text())!=expected: raise ValueError('basis prediction lock mismatch')
 panel=Panel.load(task,VERSIONS)
 groups=by_formula(panel.formulas)
 supports={(t,s):p for t,s,p in bins(groups,panel.poor,panel.sites)}
 labels=panel.labels(); pred=panel.pred
 error=np.abs(pred-labels[None,:,None])
 dest=Path('evidence/results')/f'{task}-basis'; dest.mkdir(parents=True,exist_ok=True)
 write_csv(dest/'bins.csv',bin_results(supports,panel.models,np.stack([error,error<.1,error<.05],axis=-1)))
 write_csv(dest/'persistence.csv',longitudinal(supports,panel.models,np.stack([error,error<.1,error<.05],axis=-1)))
 write_csv(dest/'change.csv',decomposition(supports,panel.models,np.stack([error,error<.1,error<.05],axis=-1)))
 print('scored',task,'models',panel.models,'rows',len(panel.rows))
if __name__=='__main__':
 for task in __import__('sys').argv[1:]: run(task)
