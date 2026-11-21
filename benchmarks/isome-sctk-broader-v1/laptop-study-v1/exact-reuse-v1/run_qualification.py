"""Bounded kernel-only qualification. No nonlinear material solve."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import signal
import time
import tomllib
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT.parent / 'isome-reference'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify():
    manifest = json.loads((ROOT / 'SOURCES.json').read_text())
    for name, expected in manifest.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Changed qualification source: ' + name)
    reference = load('reference_controller', PACKAGE / 'run_reference.py')
    reference.verify_inputs()
    return manifest, reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--julia', required=True)
    parser.add_argument('--depot', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sources, reference = verify()
    supervisor = load('qualified_supervisor', ROOT.parent / 'portable-kernel/run.py')
    supervisor.time = SimpleNamespace(monotonic=reference.clock, sleep=time.sleep)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = {'status': 'failed', 'scope': 'fixed-input kernel equivalence only',
              'sources': sources, 'input_manifest_sha256': reference.sha(PACKAGE / 'INPUTS.json'),
              'limits': {'checked_seconds': 180, 'memory_enforced': False,
                         'polled_output_threshold_bytes': supervisor.DISK_LIMIT - 65536}}
    env = dict(os.environ, JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               JULIA_DEPOT_PATH=str(Path(args.depot).resolve()), JULIA_PKG_OFFLINE='true',
               JULIA_PKG_PRECOMPILE_AUTO='0', GKSwstype='100')
    start = reference.clock()
    def cancel(signum, frame):
        raise KeyboardInterrupt('Cancelled by signal ' + str(signum))
    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        command = [args.julia, '--startup-file=no', '--history-file=no',
                   f'--project={PACKAGE / "env"}', str(ROOT / 'qualify.jl'), str(PACKAGE), str(output)]
        result['receipt'] = supervisor.bounded(command, ROOT, env, start + 180, output,
                                               output / 'console.log')
        data = tomllib.loads((output / 'MEASUREMENTS.toml').read_text())
        if data['completed_contexts'] != 3 or len(data['comparisons']) != 144 or not data['all_bitwise_equal']:
            raise ValueError('Incomplete equivalence evidence')
        if verify()[0] != sources:
            raise ValueError('Qualification sources changed')
        supervisor.check_limits(start + 180, output)
        result['status'] = 'bitwise_kernel_equivalence_passed'
    except BaseException as error:
        result['failure'] = repr(error)
        raise
    finally:
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        result.update(wall_seconds=reference.clock()-start,
                      max_individual_child_rss_bytes=int(usage.ru_maxrss * (1 if platform.system() == 'Darwin' else 1024)),
                      output_bytes_before_receipt=supervisor.disk_bytes(output))
        (output / 'RESULT.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
