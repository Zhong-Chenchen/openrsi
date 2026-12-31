#!/usr/bin/env python3
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

values = np.genfromtxt('results/envelope.csv', delimiter=',', names=True)
years = values['year_besselian']
z = values['real_mas'] + 1j * values['imaginary_mas']
phase = np.rad2deg(np.unwrap(np.angle(z)))
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                               gridspec_kw={'height_ratios': [2, 1]})
fig.patch.set_facecolor('#fcfcfa')
for ax in (ax1, ax2):
    ax.set_facecolor('#fcfcfa')
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(alpha=.18)
for event_year, color in ((1926.6, '#a35c43'), (2017.75, '#295b7a')):
    ax1.axvline(event_year, color=color, alpha=.6, linestyle='--', linewidth=1)
    ax2.axvline(event_year, color=color, alpha=.6, linestyle='--', linewidth=1)
ax1.plot(years, abs(z), color='#1f5a75', lw=1.8)
ax1.scatter([1926.6, 2017.75], [37.1245, 13.8075], color=['#a35c43', '#295b7a'], zorder=3)
ax1.set_ylabel('CW coefficient amplitude (mas)')
ax1.set_title('C01 Chandler-band local coefficient', loc='left', weight='bold')
ax1.text(.01, .93, '8-year Hann window · 0.848 cycles/year', transform=ax1.transAxes,
         color='#545d64', va='top', fontsize=9)
ax2.plot(years, phase, color='#8e6842', lw=1.4)
ax2.set_ylabel('Unwrapped phase (degrees)')
ax2.set_xlabel('Besselian year')
fig.tight_layout()
Path('results').mkdir(exist_ok=True)
fig.savefig('results/envelope.png', dpi=170)
