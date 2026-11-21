"""Run the frozen scalar Nb bisection. No DFT or resolved SCTK calculation."""
import argparse
import ctypes
from functools import lru_cache
from types import SimpleNamespace
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import signal
import subprocess
import threading
import time
import tomllib

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def mach_clock():
    library = ctypes.CDLL('/usr/lib/libSystem.B.dylib')
    class Timebase(ctypes.Structure):
        _fields_ = [('numer', ctypes.c_uint32), ('denom', ctypes.c_uint32)]
    scale = Timebase()
    if library.mach_timebase_info(ctypes.byref(scale)) != 0 or not scale.numer or not scale.denom:
        raise RuntimeError('Unavailable Mach continuous clock')
    library.mach_continuous_time.restype = ctypes.c_uint64
    return library, scale.numer / scale.denom / 1e9


def clock():
    if platform.system() == 'Darwin':
        library, factor = mach_clock()
        return library.mach_continuous_time() * factor
    return time.clock_gettime(time.CLOCK_BOOTTIME)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_inputs(root=ROOT):
    manifest = json.loads((root / 'INPUTS.json').read_text())
    for name, item in manifest['files'].items():
        if sha(root / name) != item['sha256']:
            raise ValueError('Input/source changed: ' + name)
    if sha(root / 'EXPECTED_PARAMETERS.json') != manifest['expected_parameters_sha256']:
        raise ValueError('Expected parameter reference changed')
    supervisor = root.parent / 'portable-kernel/run.py'
    if sha(supervisor) != manifest['supervisor_sha256']:
        raise ValueError('Unqualified supervisor')
    return manifest


def inspect_point(path, temperature):
    runtime = tomllib.loads((path / 'runtime.toml').read_text())
    if runtime['julia'] != '1.10.10' or runtime['julia_threads'] != 1 or runtime['blas_threads'] != 1:
        raise ValueError('Runtime mismatch')
    if runtime['isome_module_sha256'] != sha(ROOT / 'vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl'):
        raise ValueError('Foreign loaded IsoME')
    parsed = tomllib.loads((path / 'parsed.toml').read_text())
    raw = tomllib.loads((path / 'raw.toml').read_text())
    expected = json.loads((ROOT / 'EXPECTED_PARAMETERS.json').read_text())
    actual = parsed['parameters']
    if actual.keys() != expected.keys():
        raise ValueError('Parameter schema mismatch')
    for key, value in expected.items():
        same = actual[key] == value if isinstance(value, (str, bool)) else math.isclose(actual[key], value, rel_tol=1e-11, abs_tol=1e-12)
        if not same:
            raise ValueError('Changed physical parameter: ' + key)
    before, after = parsed['parser_arguments'], parsed['solver_arguments']
    if before['N_it'] != 5000 or after != dict(before, N_it=100000):
        raise ValueError('Unexpected adapter mutation')
    for key in ('mu', 'typEl', 'omega_c', 'muc_ME', 'muc_AD', 'minGap', 'conv_thr',
                'cDOS_flag', 'include_Weep', 'mu_flag', 'N_it'):
        if after[key] != actual[key]:
            raise ValueError('Native argument/summary mismatch: ' + key)
    if raw['parameters_after'] != actual or raw['arguments_after'] != after:
        raise ValueError('Solver argument mutation')
    if raw['temperature_K'] != temperature or raw['kind'] != 'physics' or raw['arm'] != 'cutoff_converted':
        raise ValueError('Point identity mismatch')
    text = (path / 'trace.log').read_text()
    counts = [text.count(s) for s in ('Convergence achieved for T =', 'gap value already smaller than', 'Convergence not achieved within')]
    if 'warning' in text.lower() or sum(counts) != 1 or counts[2]:
        raise ValueError('Invalid solver termination')
    if not math.isfinite(raw['z']):
        raise ValueError('Nonfinite Z')
    gap = raw['gap_meV']
    if counts[1]:
        if not math.isnan(gap):
            raise ValueError('Threshold sentinel mismatch')
        status = 'hot'
    else:
        if not math.isfinite(gap) or gap < 0:
            raise ValueError('Invalid converged gap')
        status = 'cold' if gap >= .01 else 'hot'
    rows = re.findall(r'^\s*\|\s*(\d+)\s*\|', text, re.MULTILINE)
    if not rows or not 1 <= int(rows[-1]) <= 100000:
        raise ValueError('Invalid native iteration count')
    return {'temperature_K': temperature, 'status': status, 'iterations': int(rows[-1]),
            'gap_meV': gap if math.isfinite(gap) else None, 'z': raw['z']}


def sample_descendants(stop, observations):
    """Observe RSS only. Monitoring failure never becomes a zero sample or stop."""
    while not stop.is_set():
        try:
            text = subprocess.check_output(['/bin/ps', '-axo', 'pid=,ppid=,rss='], text=True, timeout=2)
            rows = [tuple(map(int, line.split())) for line in text.splitlines() if line.strip()]
            descendants = {os.getpid()}
            while True:
                expanded = descendants | {pid for pid, parent, _ in rows if parent in descendants}
                if expanded == descendants:
                    break
                descendants = expanded
            total = sum(rss * 1024 for pid, _, rss in rows if pid in descendants and pid != os.getpid())
            observations['samples'] += 1
            observations['peak_sampled_descendant_rss_bytes'] = max(total, observations['peak_sampled_descendant_rss_bytes'] or 0)
        except Exception as error:
            observations['errors'].append(repr(error))
        stop.wait(.25)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--julia', default='julia')
    parser.add_argument('--depot', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest = verify_inputs()
    julia = shutil.which(args.julia)
    if not julia:
        parser.error('Provide Julia 1.10.10 with --julia')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location('qualified_portable_supervisor', ROOT.parent / 'portable-kernel/run.py')
    supervisor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(supervisor)
    # Bind the reviewed supervisor to a clock that includes system sleep.
    supervisor.time = SimpleNamespace(monotonic=clock, sleep=time.sleep)
    result = {'status': 'failed', 'model': 'IsoME scalar cDOS Nb, assumed bare mu=.30',
              'input_manifest_sha256': sha(ROOT / 'INPUTS.json'), 'runner_sha256': sha(__file__),
              'platform': platform.platform(), 'python': platform.python_version(), 'points': [],
              'dependency_installation_included': False, 'limits': {'checked_batch_seconds': 2400, 'point_seconds': 420,
              'maximum_points': 9, 'memory_enforced': False, 'polled_output_threshold_bytes': supervisor.DISK_LIMIT - 65536}}
    observations = {'samples': 0, 'peak_sampled_descendant_rss_bytes': None, 'errors': []}
    stop = threading.Event()
    monitor = threading.Thread(target=sample_descendants, args=(stop, observations), daemon=True)
    env = dict(os.environ, JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', GKSwstype='100',
               JULIA_PKG_OFFLINE='true', JULIA_PKG_PRECOMPILE_AUTO='0')
    if args.depot:
        env['JULIA_DEPOT_PATH'] = str(args.depot.resolve())
    result['depot'] = env.get('JULIA_DEPOT_PATH', 'Julia default')
    start = clock()
    baseline = resource.getrusage(resource.RUSAGE_CHILDREN)
    def cancel(signum, frame):
        raise KeyboardInterrupt('Cancelled by signal ' + str(signum))
    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    monitor.start()
    try:
        low, high = 4., 16.
        for index in range(9):
            t = low if index == 0 else high if index == 1 else (low + high) / 2
            if clock() + 420 > start + 2400:
                raise TimeoutError('Insufficient batch reserve for a full point')
            dest = output / f'point-{index:02d}'
            dest.mkdir()
            command = [julia, '--startup-file=no', '--history-file=no', f'--project={ROOT / "env"}',
                       str(ROOT / 'entry.jl'), str(t), str(dest),
                       str(ROOT / 'inputs/nb-a2f-mev.dat')]
            receipt = supervisor.bounded(command, dest, env, min(start + 2400, clock() + 420),
                                         output, dest / 'stderr.txt')
            point = inspect_point(dest, t)
            point['receipt'] = receipt
            result['points'].append(point)
            if (index == 0 and point['status'] != 'cold') or (index == 1 and point['status'] != 'hot'):
                raise ValueError('Initial bounds do not bracket the transition')
            if index >= 2:
                if point['status'] == 'cold':
                    low = t
                else:
                    high = t
            if index >= 2 and high - low <= .1:
                break
        if [low, high] != [15.53125, 15.625] or len(result['points']) != 9:
            raise ValueError('Frozen reproduction bracket mismatch')
        if verify_inputs() != manifest:
            raise ValueError('Sources changed during run')
        supervisor.check_limits(start + 2400, output)
        result.update(status='specified_scalar_Nb_bracket_reproduced', bracket_K=[low, high])
    except BaseException as error:
        result['failure'] = repr(error)
        raise
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        stop.set()
        monitor.join(timeout=3)
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        result.update(wall_seconds=clock() - start,
                      child_cpu_seconds=usage.ru_utime + usage.ru_stime - baseline.ru_utime - baseline.ru_stime,
                      max_individual_child_rss_bytes=int(usage.ru_maxrss * (1 if platform.system() == 'Darwin' else 1024)),
                      advisory_memory=observations, output_bytes_before_receipt=supervisor.disk_bytes(output))
        (output / 'RESULT.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: result[k] for k in ('status', 'bracket_K', 'wall_seconds', 'max_individual_child_rss_bytes')}))


if __name__ == '__main__':
    main()
