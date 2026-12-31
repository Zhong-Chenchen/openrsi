"""Time-step check from one saved turbulent field, with identical end time."""
import json
from pathlib import Path
import numpy as np

def main():
    times=(.004,.002,.001)
    z=[np.load(Path('results')/f'dt-{dt:.3f}.npz') for dt in times]
    assert all(abs(float(s['time'][0])-16)<1e-12 and abs(float(s['time'][-1])-16.1)<1e-12 for s in z)
    h=[s['last_h'] for s in z]
    coarse=np.linalg.norm(h[0]-h[1])/np.linalg.norm(h[2])
    fine=np.linalg.norm(h[1]-h[2])/np.linalg.norm(h[2])
    result={'steps':times,'common_start':16.0,'common_end':16.1,
            'relative_coarse_medium':float(coarse),'relative_medium_fine':float(fine),
            'ratio':float(coarse/fine),
            'interpretation':'Short-time field check; not a bound on long-time statistics.'}
    print(json.dumps(result,indent=2)); assert 12 < coarse/fine < 22
    print('PASS fourth-order time refinement from turbulent restart')

if __name__=='__main__':
    main()
