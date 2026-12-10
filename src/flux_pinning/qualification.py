"""Explicit clean-film current points for supervised numerical qualification."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ.setdefault('MPLBACKEND', 'Agg')

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import resource
import shutil
import signal
import time
from typing import Any

import numpy as np
import tdgl
from .analysis import summarize_trace
from .physics import Config, epsilon_function, make_device, scales
from .reproduction import classify, write_json
from .sweep import PROTOCOL

THRESHOLDS = (.02, .08)


def certified_bracket(rows, threshold, width=.025):
    """Report an adjacent certified crossing, never bridge an unresolved point."""
    ordered = sorted(rows, key=lambda r: r['J_over_Jdp'])
    states = [classify(r['block_means_V0'], threshold) for r in ordered]
    for row, state in zip(ordered, states):
        above_mean = abs(row['mean_V0']) >= threshold
        if (state == 'above' and not above_mean) or (state == 'below' and above_mean):
            return dict(status='inconsistent_dc_mean')
    known = [state for state in states if state != 'unresolved']
    if any(a == 'above' and b == 'below' for a, b in zip(known, known[1:])):
        return dict(status='nonmonotone')
    for i, (left, right) in enumerate(zip(states, states[1:])):
        lo, hi = ordered[i]['J_over_Jdp'], ordered[i+1]['J_over_Jdp']
        rounding = 4 * np.spacing(max(abs(lo), abs(hi)))
        if left == 'below' and right == 'above' and hi - lo <= width + rounding:
            return dict(status='certified', lower=lo, upper=hi, width=hi-lo)
    return dict(status='unresolved', classifications=states)


def check_cache(c, config, summary):
    ignored = {'currents_Jdp', 'max_wall_seconds', 'threshold_V0'}
    if summary.get('protocol') != PROTOCOL:
        raise ValueError('Stale cache normalization protocol.')
    if any(config.get(k) != v for k, v in asdict(c).items() if k not in ignored):
        raise ValueError('Cached physical or numerical settings differ.')


def run(config_path, out, cache=None):
    settings = json.loads(config_path.read_text())
    c = Config(**settings['physics'])
    if c.defects_xi or c.max_wall_seconds > 3500:
        raise ValueError('Clean-film qualification only; supervised limit3500s.')
    currents = np.asarray(settings['currents_Jdp'], dtype=float)
    if currents.ndim != 1 or not len(currents) or not np.isfinite(currents).all() or np.any(np.diff(currents) <= 0):
        raise ValueError('Need finite increasing explicit current points.')
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'requested.json', settings)
    started = time.perf_counter()
    rows: list[dict[str, Any]] = []
    attempts = 0
    full = Path('.venv/full-qualification') / out.name
    full.mkdir(parents=True, exist_ok=False)
    def timeout(signum, frame):
        raise TimeoutError('Supervised batch budget exhausted; no qualified result.')
    previous = signal.signal(signal.SIGALRM, timeout)
    signal.alarm(c.max_wall_seconds)
    try:
        device = make_device(c)
        units = scales(c, device)
        device.to_hdf5(str(out / 'device.h5'))
        backend = {name: hashlib.sha256((Path(tdgl.__file__).parent / name).read_bytes()).hexdigest()
                   for name in ('device/device.py', 'solver/solver.py', 'finite_volume/mesh.py')}
        write_json(out / 'provenance.json', dict(physics=asdict(c), units=units,
            initialization='independent default state', thresholds=THRESHOLDS,
            backend_sha256=backend, mesh_sites=len(device.mesh.sites),
            mesh_max_edge_um=float(device.edge_lengths.max()),
            actual_probe_points_um=device.points[device.probe_point_indices].tolist(),
            source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in Path(__file__).parent.glob('*.py')}))
        cached = {}
        if cache is not None:
            summary = json.loads((cache / 'summary.json').read_text())
            check_cache(c, json.loads((cache / 'config.json').read_text()), summary)
            if summary['backend_source_sha256'] != backend:
                raise ValueError('Cached backend source differs.')
            old_device = tdgl.Device.from_hdf5(str(cache / 'device.h5'))
            if not (np.array_equal(old_device.mesh.sites, device.mesh.sites) and
                    np.array_equal(old_device.mesh.elements, device.mesh.elements)):
                raise ValueError('Cached mesh differs.')
            for i, row in enumerate(json.loads((cache / 'points.json').read_text())):
                cached[row['J_over_Jdp']] = (i, row)
        for index, current in enumerate(currents.tolist()):
            tick_start = time.perf_counter()
            trace_path = out / f'trace-{index:02d}.npz'
            origin: dict[str, Any]
            if current in cached:
                old_index, old_row = cached[current]
                source = cache / f'trace-{old_index:02d}.npz'
                shutil.copyfile(source, trace_path)
                origin = dict(kind='cached', source=str(source),
                              sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                              historical_runtime_s=old_row['runtime_s'])
            else:
                attempts += 1
                write_json(out / 'ledger.json', dict(fresh_attempts=attempts,
                    completed_points=len(rows), active_current_Jdp=current))
                h5 = full / f'point-{index:02d}.h5'
                options = tdgl.SolverOptions(solve_time=c.solve_time, skip_time=c.skip_time,
                    dt_init=1e-6, dt_max=c.dt_max, adaptive=True, include_screening=False,
                    terminal_psi=0, current_units='uA', field_units='mT',
                    save_every=10000, pause_on_interrupt=False, output_file=str(h5))
                total = current * units['Idp_uA']
                solution = tdgl.solve(device, options, applied_vector_potential=units['B_mT'],
                    terminal_currents={'source': total, 'drain': -total},
                    disorder_epsilon=epsilon_function(c), seed_solution=None)
                if solution is None or not np.isfinite(solution.tdgl_data.psi).all():
                    raise RuntimeError('Missing or nonfinite solution.')
                dynamics = solution.dynamics
                np.savez_compressed(trace_path, time=dynamics.time, dt=dynamics.dt,
                    voltage_V0=dynamics.voltage(), psi_final=solution.tdgl_data.psi)
                origin = dict(kind='fresh', hdf5=str(h5),
                              hdf5_sha256=hashlib.sha256(h5.read_bytes()).hexdigest())
            with np.load(trace_path) as raw:
                if not np.isfinite(raw['psi_final']).all():
                    raise RuntimeError('Nonfinite final state.')
                stats = summarize_trace(raw['time'], raw['dt'], raw['voltage_V0'], c.solve_time)
                steps = len(raw['time'])
                dt_range = [float(raw['dt'].min()), float(raw['dt'].max())]
            row = dict(index=index, J_over_Jdp=current, current_uA=current*units['Idp_uA'],
                       **stats, origin=origin, measured_steps=steps, dt_range=dt_range,
                       runtime_s=time.perf_counter()-tick_start,
                       classifications={str(t): classify(stats['block_means_V0'], t) for t in THRESHOLDS})
            rows.append(row)
            write_json(out / 'points.json', rows)
            write_json(out / 'ledger.json', dict(fresh_attempts=attempts, completed_points=len(rows),
                       cached_points=sum(r['origin']['kind'] == 'cached' for r in rows)))
            print(json.dumps(row), flush=True)
        result = dict(status='complete', fresh_attempts=attempts,
            cached_points=sum(r['origin']['kind'] == 'cached' for r in rows),
            brackets={str(t): certified_bracket(rows, t) for t in THRESHOLDS},
            runtime_s=time.perf_counter()-started,
            peak_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        write_json(out / 'summary.json', result)
        return result
    except BaseException as exc:
        write_json(out / 'failure.json', dict(error=repr(exc), fresh_attempts=attempts,
                   completed_points=len(rows), runtime_s=time.perf_counter()-started))
        raise
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--cache', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.config, args.out, args.cache)), flush=True)


if __name__ == '__main__':
    main()
