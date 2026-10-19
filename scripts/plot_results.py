"""Rebuild the teaching figure from saved raw measurements; no solver calls."""
import os
os.environ.setdefault('MPLBACKEND', 'Agg')
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

root = Path('results')
fig, axes = plt.subplots(1, 3, figsize=(14, 4))
points = json.loads((root/'clean/points.json').read_text())
summary = json.loads((root/'clean/summary.json').read_text())
current = [p['current_uA'] for p in points]
voltage = [p['mean_V0'] for p in points]
axes[0].plot(current, voltage, 'o-')
axes[0].set(xlabel='Total current I [µA]', ylabel='Mean V / V0', title='Clean film: finite-window I–V')
for case in ['reference', 'mesh', 'timestep', 'duration']:
    path = root/case/'points.json'
    rows = json.loads(path.read_text())
    axes[1].plot([p['J_over_Jdp'] for p in rows], [p['mean_V0'] for p in rows], 'o-', label=case)
axes[1].set(xlim=(.29, .46), xlabel='Nominal J / Jdp', ylabel='Mean V / V0', title='Near onset: one-factor checks')
axes[1].axhline(.02, color='0.4', ls='--', label='0.02 V0 criterion')
axes[1].legend(fontsize=8)
for case in ['reference', 'duration']:
    rows = json.loads((root/case/'points.json').read_text())
    index = next(i for i, p in enumerate(rows) if p['J_over_Jdp'] == .4)
    raw = np.load(root/case/f'trace-{index:02d}.npz')
    cfg = json.loads((root/case/'config.json').read_text())
    # Plot against time since initialization, including the discarded interval.
    axes[2].plot(raw['time']+cfg['skip_time'], raw['voltage_V0'], lw=.7, label=case)
axes[2].set(xlabel='Time since initialization [τ0]', ylabel='Instantaneous V / V0', title='J = 0.4 Jdp: slow dynamics')
axes[2].axhline(.02, color='0.4', ls='--'); axes[2].legend(fontsize=8)
fig.tight_layout(); fig.savefig(root/'overview.png', dpi=180)
