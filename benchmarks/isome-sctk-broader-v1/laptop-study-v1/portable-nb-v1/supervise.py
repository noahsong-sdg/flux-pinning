"""External whole-phase supervisor; unchanged Nb code owns numerical execution."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bundle = load('bundle_packaging', HERE / 'bundle.py')


def exited(child):
    return os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None


def execute(command, root, control, seconds, observer, cleanup, preflight,
            reserve=10, grace=5):
    start = observer.clock()
    control.mkdir(exist_ok=False)
    receipt = {'accepted': False, 'command': command, 'seconds': seconds,
               'cleanup_reserve_seconds': reserve, 'cleanup_verified': False}
    child = None
    stop = threading.Event()
    observations = {'samples': 0, 'peak_sampled_descendant_rss_bytes': None, 'errors': []}
    monitor = None
    cancelled = []
    handlers = {s: signal.signal(s, lambda signum, frame: cancelled.append(signum))
                for s in (signal.SIGTERM, signal.SIGINT)}
    def limits():
        if cancelled: raise InterruptedError('Operator cancellation')
        if observer.clock() >= start + seconds - reserve: raise TimeoutError('Whole phase cleanup boundary')
        if cleanup.disk_bytes(root) > 64 * 1024**2 - 262144: raise RuntimeError('Aggregate output cap')
        if shutil.disk_usage(root).free < 1024**3: raise RuntimeError('Disk floor')
    try:
        preflight()
        limits()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        with (control / 'console.log').open('xb') as log:
            child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                     env=env, start_new_session=True)
            receipt['pid'] = child.pid
            monitor = threading.Thread(target=observer.sample_descendants,
                                       args=(stop, observations), daemon=True)
            try:
                monitor.start()
            except Exception as error:
                observations['errors'].append(repr(error))
                monitor = None
            while not exited(child):
                limits()
                time.sleep(.05)
            cleanup.stop_owned(child)
            receipt['cleanup_verified'] = True
            receipt['returncode'] = child.returncode
            if child.returncode: raise RuntimeError('Command failed')
        preflight()
        limits()
        receipt['accepted'] = True
    except BaseException as error:
        receipt['failure'] = repr(error)
    finally:
        if child is not None and child.returncode is None:
            try:
                # Reserve its PID until cleanup; TERM reaches tc's forwarding handler.
                if not exited(child): child.send_signal(signal.SIGTERM)
                until = min(start + seconds - 4, observer.clock() + grace)
                while not exited(child) and observer.clock() < until: time.sleep(.05)
                graceful = exited(child)
                receipt['cleanup'] = cleanup.stop_owned(child)
                receipt['cleanup_verified'] = graceful
                receipt['returncode'] = child.returncode
                if not graceful:
                    receipt['cleanup_limitation'] = 'Forced parent cleanup cannot certify detached descendants; HOLD'
            except BaseException as error:
                receipt['cleanup_error'] = repr(error)
        stop.set()
        if monitor is not None: monitor.join(timeout=2)
        for s, handler in handlers.items(): signal.signal(s, handler)
        observations['errors'] = observations['errors'][:16]
        receipt.update(elapsed_seconds=observer.clock() - start,
                       advisory_memory=observations, logical_bytes=cleanup.disk_bytes(root))
        if receipt['elapsed_seconds'] >= seconds or not receipt['cleanup_verified']:
            receipt['accepted'] = False
        with (control / 'HOST.json').open('x') as f:
            json.dump(receipt, f, indent=2, allow_nan=False)
            f.write('\n')
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase', choices=('qualify', 'benchmark'))
    for name in ('bundle', 'output', 'julia', 'depot'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    b, output = args.bundle.resolve(), args.output.resolve()
    manifest = json.loads((HERE / 'FILES.json').read_text())
    # Tiny helper import is outside the envelope; verify its exact bytes first.
    for name in ('isome-reference/run_reference.py', 'portable-kernel/run.py'):
        if bundle.digest((b / name).read_bytes()) != manifest['files'][name]['sha256']:
            raise ValueError('Unqualified supervision helper')
    observer = load('sleep_clock', b / 'isome-reference/run_reference.py')
    cleanup = load('owned_cleanup', b / 'portable-kernel/run.py')
    output.mkdir(exist_ok=True)
    if args.phase == 'qualify':
        command = [sys.executable, '-E', '-B', '-S', str(b / 'current-scalar-v1/run.py'),
                   '--phase', 'qualify', '--output', str(output / 'qualification-001')]
    else:
        command = [sys.executable, '-E', '-B', '-S', str(b / 'decision-contract-v1/tc.py'),
                   'run', '--output', str(output / 'benchmark-001'),
                   '--qualification', str(output / 'qualification-001/qualify'),
                   '--threshold', '12', '--threshold', '15.5', '--threshold', '16']
    command += ['--julia', str(args.julia.resolve()), '--depot', str(args.depot.resolve())]
    result = execute(command, output, output / ('supervisor-' + args.phase),
                     180 if args.phase == 'qualify' else 2400, observer, cleanup,
                     lambda: bundle.verify(b, manifest))
    print(json.dumps(result, indent=2))
    return 0 if result['accepted'] else 1


if __name__ == '__main__': sys.exit(main())
