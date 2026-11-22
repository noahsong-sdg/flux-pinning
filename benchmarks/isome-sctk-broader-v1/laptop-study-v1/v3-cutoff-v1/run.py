"""Single180s owned follow-up; no retries and no old source mutations."""
import argparse
import json
import os
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('public_runner',ROOT.parent/'public-panel-audit-v1/run.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
reader=p.load('followup_reader',ROOT/'read_results.py')


def verify():
    pins=json.loads((ROOT/'SOURCES.json').read_text())
    if not all(reader.p.sha(path)==digest for path,digest in pins.items()):raise ValueError('Changed follow-up closure')
    return pins


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('julia','depot','output','panel-qualification'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();observer=p.load('follow_observer',ROOT.parent/'isome-reference/run_reference.py');start=observer.clock()
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False);receipt=dict(accepted=False,phase='V3Si-cutoff-followup',limits=dict(seconds=180,output_bytes=64*1024**2,free_disk_bytes=1024**3,memory_enforced=False))
    try:
        pins=verify();receipt['sources']=pins;oldpins,oldreader=p.verify();p.panel_qualification(args,oldpins,oldreader)
        if p.shutil.disk_usage(output).free<1024**3+64*1024**2:raise RuntimeError('Initial disk/output reserve')
        elapsed=observer.clock()-start
        if elapsed>=20:raise TimeoutError('Preflight exhausted reserve')
        owned=p.load('follow_owned',ROOT.parent/'portable-kernel/run.py')
        env=dict(os.environ,JULIA_DEPOT_PATH=str(args.depot.resolve()),JULIA_LOAD_PATH='@:@stdlib',JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',JULIA_PKG_OFFLINE='true',JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
        command=[str(args.julia.resolve()),'--startup-file=no','--history-file=no','--compiled-modules=no','--project='+str(ROOT.parent/'current-scalar-v1/env'),str(ROOT/'search.jl'),str(output/'panel')];receipt['command']=command
        p.execute(command,output,env,observer,owned,receipt,180-elapsed)
        if receipt['pid']!=reader.read(output/'panel/RUNTIME.toml')['pid']:raise ValueError('Runtime PID')
        audit=reader.material(output/'panel');(output/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
        if verify()!=pins or observer.clock()-start>180:raise ValueError('Final pins/deadline')
        receipt['accepted']=True
    except BaseException as exc:receipt['failure']=repr(exc);raise
    finally:
        receipt['whole_wall_seconds']=observer.clock()-start;(output/'PROCESS.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
