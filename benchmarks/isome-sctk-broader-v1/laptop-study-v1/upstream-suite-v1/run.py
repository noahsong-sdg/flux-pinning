"""One bounded, byte-exact released suite invocation; no package installation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def preflight():
    for name, digest in json.loads((ROOT/'SOURCES.json').read_text()).items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Changed source: '+name)


def baseline_gate():
    import read_results
    if not read_results.arm('baseline')['numerical_health_passed']:
        raise ValueError('Baseline has native numerical-failure markers')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arm', choices=('baseline','patched'))
    parser.add_argument('--julia', type=Path, required=True)
    parser.add_argument('--depot', type=Path, required=True)
    args=parser.parse_args()
    preflight()
    if args.arm == 'patched':
        baseline_gate()
    path=ROOT.parent/'portable-nb-v1/supervise.py'
    spec=importlib.util.spec_from_file_location('reviewed_supervisor',path)
    s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    observer=s.load('clock_observer',ROOT.parent/'isome-reference/run_reference.py')
    cleanup=s.load('owned_cleanup',ROOT.parent/'portable-kernel/run.py')
    output=ROOT/'results';output.mkdir(exist_ok=True)
    control=output/args.arm
    command=[str(args.julia.resolve()),'--startup-file=no','--history-file=no',
             '--compiled-modules=no','--color=no','--project='+str(ROOT/args.arm/'env'),
             str(ROOT/'driver.jl'),args.arm,str(control)]
    old=dict(os.environ)
    try:
        os.environ.update(JULIA_DEPOT_PATH=str(args.depot.resolve()),JULIA_LOAD_PATH='@:@stdlib',
                          JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',GKSwstype='100',
                          JULIA_PKG_OFFLINE='true')
        receipt=s.execute(command,ROOT,control,1800,observer,cleanup,preflight)
    finally:
        os.environ.clear();os.environ.update(old)
    print(json.dumps(receipt,indent=2))
    return 0 if receipt['accepted'] else 1


if __name__=='__main__': sys.exit(main())
