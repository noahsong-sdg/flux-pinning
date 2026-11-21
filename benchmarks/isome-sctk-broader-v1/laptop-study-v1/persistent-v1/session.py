"""Own one Julia process, with a fresh request and point deadline for each solve."""
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import platform
import signal
import subprocess
import threading
import time
import tomllib

ROOT = Path(__file__).resolve().parent


def wait_for(child, marker, deadline, shared, supervisor):
    while True:
        supervisor.check_limits(deadline, shared)
        if marker is not None and marker.exists():
            return tomllib.loads(marker.read_text())
        status = os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
        if status is not None:
            if marker is not None:
                raise RuntimeError('Worker exited before completion marker: ' + str(marker))
            return None
        time.sleep(.05)


def check_completion(data, request, pid, digest):
    expected = {key: request[key] for key in ('sequence', 'temperature_K', 'destination')}
    expected.update(worker_pid=pid, request_sha256=digest)
    if data != expected:
        raise ValueError('Completion identity mismatch')


def run_session(package, args, output, shared, reference, supervisor, fixture=False):
    output.mkdir(parents=True, exist_ok=False)
    start = reference.clock()
    limit = 180 if fixture else 1200
    point_limit = 30 if fixture else 420
    result = {'status': 'failed', 'execution_kind': 'fixture' if fixture else 'physics', 'points': [],
              'controller_sha256': reference.sha(__file__), 'input_manifest_sha256': reference.sha(package/'INPUTS.json'),
              'limits': {'arm_seconds': limit, 'point_seconds': point_limit, 'memory_enforced': False}}
    observations = {'samples': 0, 'peak_sampled_descendant_rss_bytes': None, 'errors': []}
    stop = threading.Event()
    monitor = threading.Thread(target=reference.sample_descendants, args=(stop, observations), daemon=True)
    baseline = resource.getrusage(resource.RUSAGE_CHILDREN)
    child = None
    def cancel(signum, frame):
        raise KeyboardInterrupt('Cancelled by signal ' + str(signum))
    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    env = dict(os.environ, JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               JULIA_DEPOT_PATH=str(Path(args.depot).resolve()), JULIA_PKG_OFFLINE='true',
               JULIA_PKG_PRECOMPILE_AUTO='0', GKSwstype='100')
    command = [args.julia, '--startup-file=no', '--history-file=no', f'--project={package/"env"}',
               str(ROOT/('fixture.jl' if fixture else 'server.jl')), str(package), str(output)]
    result['command'] = command
    result['entrypoint_sha256'] = reference.sha(command[4])
    monitor.start()
    try:
        supervisor.check_limits(start + point_limit, shared)
        with (output/'console.log').open('xb') as stream:
            child = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.PIPE,
                                     stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                ready = wait_for(child, output/'ready.toml', start+point_limit, shared, supervisor)
                if ready['worker_pid'] != child.pid or ready['sequence'] != 0 or ready['execution_kind'] != result['execution_kind']:
                    raise ValueError('Worker startup identity mismatch')
                result['startup_seconds'] = reference.clock()-start
                low, high = 4., 16.
                for index in range(3 if fixture else 9):
                    if reference.clock()+point_limit > start+limit:
                        raise TimeoutError('Insufficient full-point reserve')
                    t = (10.,16.,10.)[index] if fixture else low if index == 0 else high if index == 1 else (low+high)/2
                    dest = output/f'point-{index:02d}'
                    dest.mkdir()
                    request = {'sequence': index+1, 'temperature_K': t, 'destination': str(dest),
                               'spectrum': str(package/'inputs/nb-a2f-mev.dat')}
                    text = ''.join(key+' = '+json.dumps(value)+'\n' for key,value in request.items())
                    (dest/'request.toml').write_text(text)
                    point_start = start if index == 0 else reference.clock()
                    child.stdin.write(base64.b64encode(text.encode())+b'\n')
                    child.stdin.flush()
                    complete = wait_for(child,dest/'complete.toml',min(start+limit,point_start+point_limit),shared,supervisor)
                    check_completion(complete,request,child.pid,hashlib.sha256(text.encode()).hexdigest())
                    point = {'temperature_K':t, 'fixture':True} if fixture else reference.inspect_point(dest,t)
                    point.update(sequence=index+1,wall_seconds=reference.clock()-point_start)
                    result['points'].append(point)
                    if not fixture:
                        if index < 2 and point['status'] != ('cold' if index == 0 else 'hot'):
                            raise ValueError('Initial points do not bracket transition')
                        if index >= 2:
                            if point['status'] == 'cold': low=t
                            else: high=t
                child.stdin.close()
                wait_for(child,None,start+limit,shared,supervisor)
            finally:
                result['cleanup'] = supervisor.stop_owned(child)
                if not child.stdin.closed:
                    try:
                        child.stdin.close()
                    except BrokenPipeError:
                        pass # An already failed worker can close its input first.
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode,command)
        if not fixture and [low,high] != [15.53125,15.625]:
            raise ValueError('Frozen bracket mismatch')
        supervisor.check_limits(start+limit,shared)
        result.update(status='fixture_completed' if fixture else 'persistent_bracket_completed')
        if not fixture: result['bracket_K']=[low,high]
    except BaseException as error:
        result['failure']=repr(error)
        raise
    finally:
        stop.set()
        monitor.join(timeout=3)
        for sig,handler in handlers.items(): signal.signal(sig,handler)
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        result.update(wall_seconds=reference.clock()-start,
                      child_cpu_seconds=usage.ru_utime+usage.ru_stime-baseline.ru_utime-baseline.ru_stime,
                      max_individual_child_rss_cumulative_bytes=int(usage.ru_maxrss*(1 if platform.system()=='Darwin' else 1024)),
                      advisory_memory=observations)
        (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
