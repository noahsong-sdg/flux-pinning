"""Qualify a pinned Julia environment with an empty, isolated dependency depot."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import threading
import time
import tomllib

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
SECONDS = 900
DISK_BYTES = 2 * 1024**3
FREE_BYTES = 2 * 1024**3


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_limits(reference, supervisor, deadline, output):
    if reference.clock() >= deadline:
        raise TimeoutError('Installation deadline')
    if supervisor.disk_bytes(output) >= DISK_BYTES - 65536:
        raise RuntimeError('Installation disk threshold')
    if shutil.disk_usage(output).free < FREE_BYTES:
        raise RuntimeError('Installation free-space reserve')


def environment(depot):
    return dict(os.environ, JULIA_DEPOT_PATH=str(depot), JULIA_LOAD_PATH='@:@stdlib',
                JULIA_PKG_PRECOMPILE_AUTO='0', JULIA_PKG_OFFLINE='false',
                JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', GKSwstype='100')


def run(julia, output):
    reference = load('reference', STUDY / 'isome-reference/run_reference.py')
    supervisor = load('supervisor', STUDY / 'portable-kernel/run.py')
    reference.verify_inputs()
    output.mkdir(parents=True, exist_ok=False)
    start = reference.clock()
    result = {'accepted': False, 'scope': 'fresh depot on existing host and runtime',
              'limits': {'seconds': SECONDS, 'logical_bytes': DISK_BYTES,
                         'free_bytes': FREE_BYTES, 'memory_enforced': False}}
    observations = {'samples': 0, 'peak_sampled_descendant_rss_bytes': None, 'errors': []}
    stop = threading.Event()
    monitor = threading.Thread(target=reference.sample_descendants, args=(stop, observations), daemon=True)
    def cancel(signum, frame):
        raise KeyboardInterrupt('Cancelled by signal ' + str(signum))
    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        check_limits(reference, supervisor, start + SECONDS, output)
        package = output / 'reference'
        package.mkdir()
        for name in ('env', 'vendor'):
            shutil.copytree(STUDY / 'isome-reference' / name, package / name)
        pins = {str(p.relative_to(package)): reference.sha(p)
                for p in package.rglob('*') if p.is_file()}
        result['source_sha256'] = pins
        result['runner_sha256'] = reference.sha(__file__)
        result['installer_sha256'] = reference.sha(ROOT / 'install.jl')
        depot = output / 'depot'
        depot.mkdir()
        command = [str(julia), '--startup-file=no', '--history-file=no', '--compiled-modules=no',
                   '--project=' + str(package / 'env'), str(ROOT / 'install.jl'), str(output / 'LOAD.toml')]
        result['command'] = command
        result['environment'] = {key: value for key, value in environment(depot).items()
                                 if key.startswith('JULIA_') or key in ('OPENBLAS_NUM_THREADS', 'GKSwstype')}
        monitor.start()
        with (output / 'install.log').open('xb') as log:
            child = subprocess.Popen(command, cwd=output, env=environment(depot), stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            result['pid'] = child.pid
            try:
                while True:
                    check_limits(reference, supervisor, start + SECONDS, output)
                    if os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None:
                        break
                    time.sleep(1)
            finally:
                result['cleanup'] = supervisor.stop_owned(child)
            result['returncode'] = child.returncode
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, command)
        data = tomllib.loads((output / 'LOAD.toml').read_text())
        if data['depot_path'] != [str(depot)] or data['load_path'] != ['@', '@stdlib']:
            raise ValueError('Dependency isolation mismatch')
        if data['accepted'] is not True:
            raise ValueError('Load not accepted')
        if any(reference.sha(package / name) != digest for name, digest in pins.items()):
            raise ValueError('Copied source changed')
        reference.verify_inputs()
        check_limits(reference, supervisor, start + SECONDS, output)
        result.update(accepted=True, load=data)
    except BaseException as error:
        result['failure'] = repr(error)
        raise
    finally:
        stop.set()
        if monitor.ident is not None:
            monitor.join(timeout=3)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        result.update(wall_seconds=reference.clock()-start, advisory_memory=observations,
                      logical_bytes_before_receipt=supervisor.disk_bytes(output),
                      child_highwater_raw=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
        (output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--julia', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.julia.resolve(), args.output.resolve()), indent=2))
