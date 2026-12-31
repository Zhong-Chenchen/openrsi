"""Construct a periodic, known-angle triangular bicrystal and audit classifiers."""
import csv
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from analyze import SPACING, bonds, measure, orientational_order


def bicrystal(offset):
    """Oppositely tilted triangular grains with y-commensurate boundary vectors."""
    # (m,n)=(-2,5) gives the vector (1/2,5 sqrt(3)/2)a.
    # Its tilt away from vertical is atan(1/(5 sqrt(3))).
    a=SPACING
    angle=np.arctan(1/(5*np.sqrt(3)))
    box=np.array([30.0,4*np.sqrt(19)])*a
    points=[]
    for sign in (-1,1):
        theta=sign*angle
        rotation=np.array([[np.cos(theta),-np.sin(theta)],
                           [np.sin(theta), np.cos(theta)]])
        for i in range(-80,81):
            for j in range(-80,81):
                point=np.array([i+j/2,np.sqrt(3)*j/2]) @ rotation.T * a
                if sign == 1:
                    point += np.array([offset*a,0.0])
                in_grain = (0 <= point[0] < box[0]/2 if sign == -1
                            else box[0]/2 <= point[0] < box[0])
                if in_grain and 0 <= point[1] < box[1]:
                    points.append(point)
    xy=np.array(points)
    overlaps=cKDTree(xy,boxsize=box).query_pairs(0.7*a,output_type='ndarray')
    removed=set()
    for i,j in overlaps:
        if i not in removed and j not in removed:
            removed.add(int(j))
    xy=np.delete(xy,sorted(removed),axis=0)
    # Jitter removes exact Delaunay degeneracies, with a fixed reproducible seed.
    xy=(xy+np.random.default_rng(123).normal(0,1e-5*a,xy.shape))%box
    return xy,box,2*angle,len(removed)


def main():
    rows=[]
    for offset in (0.0,0.2,0.4,0.6,0.8):
        xy,box,angle,removed=bicrystal(offset)
        u,v,degree=bonds(xy,box)
        psi=orientational_order(xy,box,u,v,degree)
        scaled=xy[:,0]/SPACING
        left=np.mean(psi[(scaled>3)&(scaled<12)])
        right=np.mean(psi[(scaled>18)&(scaled<27)])
        measured_angle=np.angle(right*np.conj(left))/6
        for gap in (2.15,4.0,5.6,8.0):
            obs=measure(xy,box,gap=gap)
            rows.append(dict(offset_a=offset,n=len(xy),removed=removed,gap_a=gap,
                             design_angle_deg=np.rad2deg(angle),
                             measured_angle_deg=np.rad2deg(measured_angle),
                             left_psi6=abs(left),right_psi6=abs(right),
                             defects=obs['defects'],pairs=obs['dislocation_pairs'],
                             largest_defect_cluster=obs['largest_defect_cluster'],
                             large_cluster_fraction=obs['cluster_ge6_fraction'],
                             array_fraction=obs['array_fraction'],gb_fraction=obs['gb_fraction']))
    out=Path('results/bicrystal.csv')
    with out.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(out.read_text())


if __name__=='__main__':
    main()
