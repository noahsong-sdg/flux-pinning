"""Relocatable synthetic equivalence test. This is not a Tc calculation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import time

ROOT = Path(__file__).resolve().parent
DISK_LIMIT = 64 * 1024**2
MEMORY_TARGET = 512 * 1024**2  # Report only. Never terminate on RSS.


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_sources(root=ROOT):
    manifest = json.loads((root / 'SOURCE_MANIFEST.json').read_text())
    for name, entry in manifest['sources'].items():
        if sha(root / name) != entry['sha256']:
            raise ValueError('Changed source: ' + name)
    if sha(root / 'COPYING') != manifest['license_sha256']:
        raise ValueError('Changed license')
    return manifest


def disk_bytes(path):
    return sum(p.stat().st_size for p in path.rglob('*') if p.is_file())


def check_limits(deadline, output):
    if time.monotonic() >= deadline:
        raise TimeoutError('Global wall-time limit')
    # Reserve receipt space. This is a polled stop threshold, not a filesystem quota.
    if disk_bytes(output) > DISK_LIMIT - 65536:
        raise RuntimeError('Output disk threshold')


def stop_owned(child):
    """The caller has not reaped this child, so its group identifier cannot recycle."""
    try:
        try:
            os.killpg(child.pid, signal.SIGKILL)
            return 'group_signal_sent'
        except ProcessLookupError:
            return 'group_absent'
        except PermissionError:
            # Darwin can reject signals to a group with only exited zombies.
            rows = subprocess.check_output(['/bin/ps', '-axo', 'pgid=,stat='],
                                           text=True, timeout=2)
            members = []
            for row in rows.splitlines():
                if not row.strip():
                    continue
                fields = row.split()
                if len(fields) != 2 or not fields[0].isdigit():
                    raise ValueError('Malformed cleanup process census')
                if int(fields[0]) == child.pid:
                    members.append(fields[1])
            if any(not state.startswith('Z') for state in members):
                raise
            return 'permission_denied_but_no_live_group_members'
    finally:
        child.wait(timeout=2)


def bounded(command, directory, env, deadline, output, log):
    """Keep the unreaped group leader's PID reserved until group cleanup."""
    check_limits(deadline, output)
    started = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with log.open('xb') as stream:
        child = subprocess.Popen(command, cwd=directory, env=env, stdout=stream,
                                 stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while True:
                check_limits(deadline, output)
                # WNOWAIT leaves the leader unreaped, even if its descendants outlive it.
                status = os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
                if status is not None:
                    break
                time.sleep(.05)
        finally:
            cleanup = stop_owned(child)
        check_limits(deadline, output)
        if child.returncode:
            raise subprocess.CalledProcessError(child.returncode, command)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {'command': command, 'cleanup': cleanup, 'wall_seconds': time.monotonic() - started,
            'child_cpu_seconds': after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime}


def compare_payloads(paths):
    digests = [sha(p) for p in paths]
    if len(set(digests)) != 1:
        raise ValueError('Serial/parallel payload mismatch')
    return digests[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--compiler', default='gfortran')
    parser.add_argument('--seconds', type=float, default=180)
    args = parser.parse_args()
    if not 0 < args.seconds <= 180:
        parser.error('Wall budget must be positive and at most 180 seconds')
    manifest = verify_sources()
    compiler = shutil.which(args.compiler)
    if not compiler:
        parser.error('Install GNU Fortran or supply --compiler')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)  # Never overwrite old evidence.
    start = time.monotonic()
    result = {'status': 'failed', 'scope': 'synthetic kernel only', 'material_Tc': None,
              'source_manifest_sha256': sha(ROOT / 'SOURCE_MANIFEST.json'),
              'runner_sha256': sha(Path(__file__)),
              'platform': platform.platform(), 'commands': [], 'runs': [],
              'limits': {'wall_seconds': args.seconds, 'output_bytes': DISK_LIMIT,
                         'rss_target_bytes': MEMORY_TARGET, 'rss_enforced': False}}
    env = dict(os.environ, OMP_DYNAMIC='FALSE', OMP_NUM_THREADS='1',
               OMP_MAX_ACTIVE_LEVELS='1', OPENBLAS_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1')
    flags = ['-O2', '-ffp-contract=off', '-ffree-line-length-none', '-fcheck=all',
             '-ffpe-trap=invalid,zero,overflow', '-fbacktrace']
    blas = ['-framework', 'Accelerate'] if platform.system() == 'Darwin' else ['-lblas']
    payloads = []
    try:
        version = bounded([compiler, '--version'], output, env, start + args.seconds,
                          output, output / 'compiler.log')
        result['commands'].append(version)
        for branch in ('serial', 'parallel'):
            work = output / branch
            work.mkdir()
            commands = [
                [compiler, *flags, '-fopenmp', '-c', str(ROOT / 'src/fixture_state.f90')],
                [compiler, *flags, *(['-frecursive'] if branch == 'parallel' else []),
                 '-c', str(ROOT / 'src' / branch / 'weight.f90')],
                [compiler, *flags, '-fopenmp', 'fixture_state.o', 'weight.o',
                 *[str(ROOT / 'src' / branch / n) for n in
                   ('cached_kel.f90', 'cached_phonon.f90', 'tiled_operator.f90')],
                 str(ROOT / 'src/block_linear_operator.f90'), str(ROOT / 'src/fixture.f90'),
                 *blas, '-o', str(work / 'fixture.x')]]
            for index, command in enumerate(commands):
                result['commands'].append(bounded(command, work, env, start + args.seconds,
                                                 output, work / f'build-{index}.log'))
            for workers in ([1] if branch == 'serial' else [1, 2, 4]):
                run = work / f'workers-{workers}'
                run.mkdir()
                receipt = bounded([str(work / 'fixture.x'), str(workers)], run, env,
                                  start + args.seconds, output, run / 'run.log')
                log = (run / 'run.log').read_text()
                if 'PASSED' not in log or log.count('AGGREGATE_WORKER_CACHE') != 4:
                    raise ValueError('Incomplete fixture telemetry')
                payload = run / 'payload.bin'
                if payload.stat().st_size != 1212928:
                    raise ValueError('Unexpected fixture size')
                payloads.append(payload)
                result['runs'].append(dict(branch=branch, workers=workers, **receipt))
        check_limits(start + args.seconds, output)
        result['payload_sha256'] = compare_payloads(payloads)
        if verify_sources() != manifest:
            raise ValueError('Source manifest changed during test')
        check_limits(start + args.seconds, output)
        result['status'] = 'bitwise_synthetic_equivalence_passed'
    except BaseException as error:
        result['error'] = repr(error)
        raise
    finally:
        result['wall_seconds'] = time.monotonic() - start
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        # Cumulative maximum individual child RSS; includes the compiler, not process-tree RSS.
        result['max_individual_child_rss_bytes'] = int(usage.ru_maxrss *
                                                     (1 if platform.system() == 'Darwin' else 1024))
        result['output_bytes_before_receipt'] = disk_bytes(output)
        (output / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('status', 'wall_seconds',
                                           'max_individual_child_rss_bytes', 'payload_sha256')}))


if __name__ == '__main__':
    main()
