"""Qualify integration, or run one paired original/cached scalar Nb batch."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import time
import tomllib
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.parent / 'isome-reference'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    manifest = json.loads((ROOT / 'SOURCES.json').read_text())
    for name, expected in manifest.items():
        if digest(ROOT / name) != expected:
            raise ValueError('Source changed: ' + name)
    reference = load('pinned_reference', REFERENCE / 'run_reference.py')
    reference.verify_inputs()
    return manifest, reference


def prepare(study):
    source_manifest = json.loads((REFERENCE / 'INPUTS.json').read_text())
    names = set(source_manifest['files']) | {'INPUTS.json', 'EXPECTED_PARAMETERS.json', 'run_reference.py', 'read_results.py'}
    for path in ('original', 'cached'):
        package = study / path
        for name in sorted(names):
            target = package / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REFERENCE / name, target)
        # Tighten only the controller budget. Physics and worker code stay unchanged.
        controller = package / 'run_reference.py'
        original_controller = controller.read_text()
        if original_controller.count('2400') != 4:
            raise ValueError('Unexpected controller budget anchors')
        changed_controller = original_controller.replace('2400', '1200')
        for old, new in [("output, dest / 'stderr.txt')", "output.parent, dest / 'stderr.txt')"),
                         ('supervisor.check_limits(start + 1200, output)',
                          'supervisor.check_limits(start + 1200, output.parent)')]:
            if changed_controller.count(old) != 1:
                raise ValueError('Unexpected combined-output control anchor')
            changed_controller = changed_controller.replace(old, new, 1)
        controller.write_text(changed_controller)
        manifest = json.loads((package / 'INPUTS.json').read_text())
        manifest['files']['run_reference.py']['sha256'] = digest(controller)
        (package / 'INPUTS.json').write_text(json.dumps(manifest, indent=2)+'\n')
    helper = study / 'portable-kernel/run.py'
    helper.parent.mkdir()
    shutil.copyfile(ROOT.parent / 'portable-kernel/run.py', helper)
    package = study / 'cached'
    variant = package / 'variant'
    variant.mkdir()
    shutil.copyfile(ROOT / 'load_solver.jl', variant / 'load_solver.jl')
    shutil.copyfile(ROOT.parent / 'exact-reuse-v1/cached_kernel.jl', variant / 'cached_kernel.jl')
    entry = package / 'entry.jl'
    old = 'converted_worker(parse(Float64, temperature), destination, spectrum)'
    text = entry.read_text()
    if text.count(old) != 1:
        raise ValueError('Unexpected entry source')
    replacement = '''Base.include(IsoME, joinpath(@__DIR__, "variant", "load_solver.jl"))
write(joinpath(destination, "generated_solver.jl"), IsoME.cached_solver_source)
open(joinpath(destination, "runtime.toml"), "a") do io
    TOML.print(io, Dict("algorithm_variant"=>"exact-scalar-reuse-v1",
        "cache_sha256"=>bytes2hex(sha256(read(joinpath(@__DIR__, "variant", "cached_kernel.jl")))) ,
        "loader_sha256"=>bytes2hex(sha256(read(joinpath(@__DIR__, "variant", "load_solver.jl")))) ,
        "generated_solver_sha256"=>bytes2hex(sha256(IsoME.cached_solver_source))))
end
converted_worker(parse(Float64, temperature), destination, spectrum; solver=IsoME.solve_eliashberg_cached)'''
    entry.write_text(text.replace(old, replacement))
    manifest = json.loads((package / 'INPUTS.json').read_text())
    for name in ('entry.jl', 'variant/cached_kernel.jl', 'variant/load_solver.jl'):
        manifest['files'][name] = {'sha256': digest(package / name), 'origin': 'local exact-reuse candidate; original inputs unchanged'}
    manifest['algorithm_variant'] = 'exact-scalar-reuse-v1'
    (package / 'INPUTS.json').write_text(json.dumps(manifest, indent=2)+'\n')


def run_arm(package, args, output):
    # No outer child controller: this process owns Julia through the reviewed helper.
    controller = load('arm_' + package.name, package / 'run_reference.py')
    previous = os.sys.argv
    os.sys.argv = [str(package / 'run_reference.py'), '--julia', args.julia,
                   '--depot', args.depot, '--output', str(output)]
    try:
        controller.main()
    finally:
        os.sys.argv = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=('qualify', 'benchmark'), required=True)
    parser.add_argument('--julia', required=True)
    parser.add_argument('--depot', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sources, reference = verify()
    if shutil.disk_usage(ROOT).free < 1024**3:
        raise RuntimeError('Less than 1 GiB of available disk space')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    supervisor = load('qualified_supervisor', ROOT.parent / 'portable-kernel/run.py')
    supervisor.time = SimpleNamespace(monotonic=reference.clock, sleep=time.sleep)
    seconds = 180 if args.phase == 'qualify' else 2400
    start = reference.clock()
    result = {'status': 'failed', 'phase': args.phase, 'sources': sources,
              'input_manifest_sha256': digest(REFERENCE / 'INPUTS.json'),
              'rss_scope': 'cumulative individual-child high-water across this process; per-arm sampled RSS is separate',
              'limits': {'checked_seconds': seconds, 'memory_enforced': False,
                         'polled_output_threshold_bytes': supervisor.DISK_LIMIT - 65536}, 'arms': []}
    env = dict(os.environ, JULIA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               JULIA_DEPOT_PATH=str(Path(args.depot).resolve()), JULIA_PKG_OFFLINE='true',
               JULIA_PKG_PRECOMPILE_AUTO='0', GKSwstype='100')
    def cancel(signum, frame):
        raise KeyboardInterrupt('Cancelled by signal ' + str(signum))
    handlers = {sig: signal.signal(sig, cancel) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        prep_start = reference.clock()
        prepare(output / 'study')
        result['preparation_seconds'] = reference.clock() - prep_start
        if args.phase == 'qualify':
            dest = output / 'qualification'
            dest.mkdir()
            package = output / 'study/cached'
            command = [args.julia, '--startup-file=no', '--history-file=no', f'--project={package / "env"}',
                       str(ROOT / 'qualify_integration.jl'), str(package), str(dest)]
            result['receipt'] = supervisor.bounded(command, ROOT, env, start + seconds,
                                                   output, dest / 'console.log')
            data = tomllib.loads((dest / 'QUALIFICATION.toml').read_text())
            if len(data['comparisons']) != 48 or not data['all_bitwise_equal']:
                raise ValueError('Incomplete large-grid evidence')
            result['status'] = 'large_grid_kernel_equivalence_passed'
        else:
            for path in ('original', 'cached'):
                if reference.clock() + 1200 > start + seconds:
                    raise TimeoutError('Insufficient full-arm reserve')
                package = output / 'study' / path
                arm_start = reference.clock()
                run_arm(package, args, output / path)
                result['arms'].append({'path': path, 'wall_seconds': reference.clock() - arm_start})
            reader_start = reference.clock()
            comparison = load('paired_saved_reader', ROOT / 'compare.py').compare(output)
            (output / 'COMPARISON.json').write_text(json.dumps(comparison, indent=2)+'\n')
            result['reader_seconds'] = reference.clock() - reader_start
            result['status'] = 'matched_operational_bracket_passed'
        if verify()[0] != sources:
            raise ValueError('Sources changed during execution')
        supervisor.check_limits(start + seconds, output)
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
