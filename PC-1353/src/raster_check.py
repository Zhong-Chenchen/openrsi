"""Independently count the mobile marked cores in the rendered thesis figure."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
import json

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label
from scipy.spatial import cKDTree
from read_msd import ROOT, verified_file


def components(bitmap):
    region, count = label(bitmap,structure=np.ones((3,3)))
    boxes = find_objects(region)
    assert len(boxes)==count
    return np.array([[(x.start+x.stop)/2,(y.start+y.stop)/2,x.stop-x.start,y.stop-y.start]
                     for y,x in boxes])


def pixel_centres(directory):
    pdf=verified_file(directory,'thesis.pdf')
    target=directory/'a3-raster'
    if not target.with_suffix('.png').exists():
        subprocess.run(['pdftoppm','-f','116','-l','116','-r','504','-x','606','-y','2378',
                        '-W','2760','-H','2028','-png','-singlefile',str(pdf),str(target)],check=True)
    pixels=np.asarray(Image.open(target.with_suffix('.png')))
    disks=components(pixels.min(2)<150)
    black=components(pixels.max(2)<30)
    # Black marks on mobile particles are separate small dots. Black marks
    # coincident with a pin merge with a cross and must be left out.
    big=black[:,2]>16
    assert np.all(black[big,3]>16) and np.all(black[~big,3]<12)
    distance,owner=cKDTree(disks[:,:2]).query(black[:,:2])
    assert distance.max()<1.5 and len(set(owner))==len(owner)
    pin=np.zeros(len(disks),bool)
    isolated=np.zeros_like(pin)
    pin[owner[big]]=True
    isolated[owner[~big]]=True
    # Frame lines in rendered page pixels at 7 pixels per point.
    x=(disks[:,0]+606-600.96)*1100/(3371.18-600.96)
    y=(4411.79-disks[:,1]-2378)*805/(4411.79-2372.40)
    r=np.column_stack([x,y])
    return r,pin,isolated


def read_image(directory):
    r,pin,isolated=pixel_centres(directory)
    x,y=r.T
    d=cKDTree(r[pin]).query(r)[0]
    border=np.minimum(r-r.min(0),r.max(0)-r).min(1)
    ll=(x<550)&(y<402.5)
    results=dict(particles=len(r),pins=int(pin.sum()),mobile_black_dots=int(isolated.sum()))
    for margin in [26.92,108.0]:
        values=[]
        for location in (ll,~ll):
            for band in (d<36,d>108):
                take=~pin & (border>margin) & band & location
                values.append([int((take&isolated).sum()),int(take.sum())])
        results[f'guard_{margin}_um']=values
    return results


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--sources',type=Path,default=ROOT/'.private/sources')
    parser.add_argument('--out',type=Path,default=ROOT/'results/a3_pixels.json')
    args=parser.parse_args()
    report=json.dumps(read_image(args.sources),indent=2)+'\n'
    args.out.write_text(report)
    print(report)
