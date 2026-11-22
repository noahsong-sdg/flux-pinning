"""Whole-phase supervision of the integrated pair, with unchanged limits."""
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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=('qualify','benchmark'))
    parser.add_argument('--julia',type=Path,required=True)
    parser.add_argument('--depot',type=Path,required=True)
    args=parser.parse_args()
    preflight()
    path=ROOT.parent/'portable-nb-v1/supervise.py'
    spec=importlib.util.spec_from_file_location('reviewed_supervisor',path)
    s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    observer=s.load('clock_observer',ROOT.parent/'isome-reference/run_reference.py')
    cleanup=s.load('owned_cleanup',ROOT.parent/'portable-kernel/run.py')
    output=ROOT/'results';output.mkdir(exist_ok=True)
    folder=output/('qualification-001' if args.phase=='qualify' else 'benchmark-001')
    command=[sys.executable,'-E','-B','-S',str(ROOT/'run.py'),'--phase',args.phase,
             '--julia',str(args.julia.resolve()),'--depot',str(args.depot.resolve()),
             '--output',str(folder)]
    if args.phase=='benchmark':
        command+=['--qualification',str(output/'qualification-001/qualify')]
    receipt=s.execute(command,output,output/('supervisor-'+args.phase),
                      180 if args.phase=='qualify' else 2400,observer,cleanup,preflight)
    print(json.dumps(receipt,indent=2))
    return 0 if receipt['accepted'] else 1


if __name__=='__main__':sys.exit(main())
