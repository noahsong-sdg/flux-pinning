"""Read local HDF5 snapshots and report cross-section current discrepancies."""
import json
from pathlib import Path
import numpy as np
import tdgl

rows = json.loads(Path('results/clean/points.json').read_text())
checks = []
for i in (3, 7):
    solution = tdgl.Solution.from_hdf5(f'results/clean/point-{i:02d}.h5')
    for x in (-.4, 0, .4):
        for n in (401, 4001):
            path = np.column_stack([np.full(n, x), np.linspace(-.8, .8, n)])
            measured = float(solution.current_through_path(path).to('uA').magnitude)
            expected = rows[i]['current_uA']
            checks.append(dict(point=i, x_um=x, path_samples=n,
                expected_uA=expected, measured_uA=measured,
                relative_error=abs(abs(measured)-expected)/expected))
Path('results/current-conservation.json').write_text(json.dumps(checks, indent=2)+'\n')
print('Largest relative discrepancy:', max(r['relative_error'] for r in checks))
