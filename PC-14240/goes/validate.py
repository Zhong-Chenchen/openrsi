#!/usr/bin/env python3
"""Regression tests for data mutation and zero-amplitude accounting."""
import csv
import numpy as np
import calibrated_injections as ci
from inject_goes import read_daily

ci.NTRAIN=32; ci.NVALID=32
cat=list(csv.DictReader((ci.HERE/'results/afino_catalogue.csv').open()))
v=next(v for v in cat if v['date']=='20110213' and v['start']=='172801')
grid,trace,scale=ci.get_trace(v,*read_daily(v['date']))
original=trace.copy()
for window in ('full','peak_400s'):
    for width in (0,15,61):
        a=ci.one(v,grid,trace,scale,window,width,np.random.default_rng(7))
        b=ci.one(v,grid,trace,scale,window,width,np.random.default_rng(7))
        assert a==b, 'same seed/input should give identical output'
        assert np.array_equal(trace,original), 'input lightcurve was changed'
        for row in a:
            assert row['response'][0] == float(row['baseline_above_threshold'])
            if row['baseline_above_threshold']: assert row['first_grid_m50'] is None
print('PASS: 6 window/detrend settings, deterministic seeds, no input mutation, zero-injection accounting')
