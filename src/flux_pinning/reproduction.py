"""Bounded TDGL onset measurement; no surrogate or optimizer is used here."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ.setdefault('MPLBACKEND', 'Agg')

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform
import resource
import signal
import time
from typing import Any

import numpy as np
import tdgl

from .analysis import summarize_trace
from .physics import Config, epsilon_function, make_device, scales


def classify(blocks, threshold):
    """A crossing must be supported by every time block, not just its mean."""
    values = np.asarray(blocks, dtype=float)
    if values.shape != (4,) or not np.isfinite(values).all():
        raise ValueError('Need four finite block means.')
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError('Need a positive finite threshold.')
    if np.all(np.abs(values) < threshold):
        return 'below'
    if np.all(values >= threshold) or np.all(values <= -threshold):
        return 'above'
    return 'unresolved'


def bisect_onset(evaluate, lower, upper, tolerance, max_points):
    """Retain a certified bracket when a midpoint is temporally unresolved."""
    if not (0 <= lower < upper and 0 < tolerance < upper - lower):
        raise ValueError('Invalid current bracket or tolerance.')
    if max_points < 2:
        raise ValueError('Need at least two endpoint evaluations.')
    left, right = evaluate(lower), evaluate(upper)
    if left != 'below' or right != 'above':
        return dict(status='unbracketed', lower=None, upper=None, points=2)
    count = 2
    def resolved():
        # Subtraction at finite grid endpoints can round a nominal .025 upward.
        rounding = 4 * np.spacing(max(abs(lower), abs(upper)))
        return upper - lower <= tolerance + rounding

    while not resolved() and count < max_points:
        middle = (lower + upper) / 2
        state = evaluate(middle)
        count += 1
        if state == 'unresolved':
            return dict(status='time_unresolved', lower=lower, upper=upper, points=count)
        if state not in ('below', 'above'):
            raise ValueError('Invalid evaluator classification.')
        if state == 'below':
            lower = middle
        else:
            upper = middle
    return dict(status='bracketed' if resolved() else 'budget_exhausted',
                lower=lower, upper=upper, points=count)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def run(config_path, out):
    settings = json.loads(config_path.read_text())
    c = Config(**settings['physics'])
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'config.json', settings)
    started = time.perf_counter()
    rows: list[dict[str, Any]] = []
    attempts = 0

    def timeout(signum, frame):
        raise TimeoutError('Pilot wall-time budget exhausted; no valid score.')

    previous = signal.signal(signal.SIGALRM, timeout)
    signal.alarm(c.max_wall_seconds)
    try:
        device = make_device(c)
        units = scales(c, device)
        device.to_hdf5(str(out / 'device.h5'))
        write_json(out / 'provenance.json', dict(
            protocol='paper-onset-pilot-v1', initialization='independent solver default',
            physics=asdict(c), units=units, python=platform.python_version(),
            platform=platform.platform(), tdgl=tdgl.__version__,
            source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in Path(__file__).parent.glob('*.py')},
            backend_sha256={name: hashlib.sha256(
                (Path(tdgl.__file__).parent / name).read_bytes()).hexdigest()
                for name in ('device/device.py', 'solver/solver.py', 'finite_volume/mesh.py')},
            mesh_sites=len(device.mesh.sites),
            mesh_max_edge_um=float(device.edge_lengths.max()),
            actual_probe_points_um=device.points[device.probe_point_indices].tolist()))

        def evaluate(current):
            nonlocal attempts
            index = attempts
            attempts += 1  # Failed attempts also consume the physics budget.
            write_json(out / 'ledger.json', dict(tdgl_attempts=attempts,
                       completed_points=len(rows), active_current_Jdp=current))
            point_start = time.perf_counter()
            options = tdgl.SolverOptions(
                solve_time=c.solve_time, skip_time=c.skip_time, dt_max=c.dt_max,
                dt_init=1e-6, adaptive=True, include_screening=False, terminal_psi=0,
                current_units='uA', field_units='mT', save_every=1000000,
                pause_on_interrupt=False, output_file=str(out / f'point-{index:02d}.h5'))
            total_current = current * units['Idp_uA']
            solution = tdgl.solve(device, options,
                applied_vector_potential=units['B_mT'],
                terminal_currents={'source': total_current, 'drain': -total_current},
                disorder_epsilon=epsilon_function(c), seed_solution=None)
            if solution is None or not np.isfinite(solution.tdgl_data.psi).all():
                raise RuntimeError('Missing solution or nonfinite order parameter.')
            dynamics = solution.dynamics
            voltage = dynamics.voltage()
            stats = summarize_trace(dynamics.time, dynamics.dt, voltage, c.solve_time)
            np.savez_compressed(out / f'trace-{index:02d}.npz', time=dynamics.time,
                dt=dynamics.dt, voltage_natural=voltage,
                psi_final=solution.tdgl_data.psi)
            row = dict(index=index, J_over_Jdp=current, current_uA=total_current,
                       **stats, runtime_s=time.perf_counter() - point_start,
                       classifications={str(t): classify(stats['block_means_V0'], t)
                                        for t in settings['thresholds']})
            rows.append(row)
            write_json(out / 'points.json', rows)
            print(json.dumps(row), flush=True)
            return row['classifications'][str(settings['primary_threshold'])]

        bracket = bisect_onset(evaluate, **settings['bisection'])
        report = dict(status='complete', onset=bracket,
                      primary_threshold_natural=settings['primary_threshold'],
                      tdgl_attempts=attempts, runtime_s=time.perf_counter() - started,
                      peak_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      claim='Numerical onset pilot only; no optimized-layout reproduction.')
        write_json(out / 'summary.json', report)
        write_json(out / 'ledger.json', dict(tdgl_attempts=attempts, completed_points=len(rows)))
        return report
    except BaseException as exc:
        write_json(out / 'failure.json', dict(error=repr(exc), tdgl_attempts=attempts,
                   completed_points=len(rows), runtime_s=time.perf_counter() - started))
        raise
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.out)), flush=True)


if __name__ == '__main__':
    main()
