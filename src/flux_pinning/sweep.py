"""Run independent current points with a hard wall-time limit and raw output."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ.setdefault('MPLBACKEND', 'Agg')
import argparse
import hashlib
from dataclasses import asdict
import json
from pathlib import Path
import platform
import resource
import signal
import subprocess
import time
import numpy as np
import matplotlib.pyplot as plt
import tdgl
from .physics import Config, make_device, scales, epsilon_function
from .analysis import summarize_trace, critical_bracket

PROTOCOL = 'natural-units-v2-independent-start'

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def timeout_handler(signum, frame):
    raise TimeoutError('Sweep wall-time budget exhausted; no valid score.')


def run(c: Config, out: Path):
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'config.json', asdict(c))
    start = time.perf_counter()
    old_handler = signal.getsignal(signal.SIGALRM)
    rows = []
    try:
        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(c.max_wall_seconds)
            device = make_device(c)
            units = scales(c, device)
            max_edge_um = float(device.edge_lengths.max())
            device.to_hdf5(str(out / 'device.h5'))
            np.savez_compressed(out / 'mesh.npz', sites_xi=device.mesh.sites, elements=device.mesh.elements)
            for i, j in enumerate(c.currents_Jdp):
                point_start = time.perf_counter()
                options = tdgl.SolverOptions(solve_time=c.solve_time, skip_time=c.skip_time,
                    dt_max=c.dt_max, dt_init=1e-6, adaptive=True, include_screening=False,
                    terminal_psi=0, current_units='uA', field_units='mT',
                    save_every=10000, pause_on_interrupt=False, output_file=str(out / f'point-{i:02d}.h5'))
                current = j * units['Idp_uA']
                solution = tdgl.solve(device, options, applied_vector_potential=units['B_mT'],
                    terminal_currents={'source': current, 'drain': -current},
                    disorder_epsilon=epsilon_function(c), seed_solution=None)
                if solution is None:
                    raise RuntimeError('Solver returned no solution.')
                if not np.isfinite(solution.tdgl_data.psi).all():
                    raise RuntimeError('Nonfinite final order parameter.')
                dynamics = solution.dynamics
                voltage = dynamics.voltage()
                np.savez_compressed(out / f'trace-{i:02d}.npz', time=dynamics.time,
                    dt=dynamics.dt, voltage_V0=voltage, psi_final=solution.tdgl_data.psi)
                stats = summarize_trace(dynamics.time, dynamics.dt, voltage, c.solve_time)
                rows.append(dict(J_over_Jdp=j, current_uA=current, **stats,
                                 dt_min=float(dynamics.dt.min()), dt_max=float(dynamics.dt.max()),
                                 runtime_s=time.perf_counter()-point_start))
                write_json(out / 'points.json', rows)
                print(f"J/Jdp={j:.3f}, V/V0={stats['mean_V0']:.6g}", flush=True)
            thresholds = {str(t): critical_bracket(c.currents_Jdp,
                [r['mean_V0'] for r in rows], t) for t in sorted({.01, c.threshold_V0, .04})}
            primary = thresholds[str(c.threshold_V0)]
            consistent = False
            if primary['status'] == 'bracketed':
                lo = c.currents_Jdp.index(primary['lower'])
                hi = c.currents_Jdp.index(primary['upper'])
                consistent = (max(abs(v) for v in rows[lo]['block_means_V0']) < c.threshold_V0
                              and min(abs(v) for v in rows[hi]['block_means_V0']) >= c.threshold_V0)
            report = dict(status='complete', protocol=PROTOCOL, units=units, thresholds=thresholds,
                backend_source_sha256={name: hashlib.sha256(
                    (Path(tdgl.__file__).parent / name).read_bytes()).hexdigest()
                    for name in ('device/device.py', 'solver/solver.py', 'finite_volume/mesh.py')},
                crossing_block_consistent=bool(consistent),
                runtime_s=time.perf_counter()-start,
                peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                rss_units='bytes on macOS; KiB on Linux', platform=platform.platform(),
                processor=subprocess.check_output(['sysctl', '-n', 'machdep.cpu.brand_string'], text=True).strip() if platform.system() == 'Darwin' else platform.processor(),
                cpu_count=os.cpu_count(), tdgl=tdgl.__version__, python=platform.python_version(),
                system_memory_bytes=int(subprocess.check_output(['sysctl', '-n', 'hw.memsize'], text=True)) if platform.system() == 'Darwin' else None,
                mesh_sites=len(device.mesh.sites), mesh_elements=len(device.mesh.elements),
                mesh_max_edge_um=max_edge_um)
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot([r['current_uA'] for r in rows], [r['mean_V0'] for r in rows], 'o-')
            ax.axhline(c.threshold_V0, color='0.4', ls='--', label=f'Threshold {c.threshold_V0} V0')
            ax.set(xlabel='Total current I [µA]', ylabel='Time-averaged voltage V / V0',
                   title='Clean 2D film: independent current starts')
            ax.legend(); fig.tight_layout(); fig.savefig(out / 'iv.png', dpi=180); plt.close(fig)
        finally:
            try:
                signal.alarm(0)
            finally:
                signal.signal(signal.SIGALRM, old_handler)
        write_json(out / 'summary.json', report)
        return report
    except BaseException as exc:
        write_json(out / 'failure.json', dict(status='failed', error=repr(exc),
                   completed_points=len(rows), runtime_s=time.perf_counter()-start))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, help='JSON configuration; omit to use the original clean-film sweep')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    config = (Config(**json.loads(args.config.read_text())) if args.config is not None
              else Config(currents_Jdp=[0., .1, .2, .3, .4, .5, .6, .8]))
    run(config, args.out)


if __name__ == '__main__':
    main()
