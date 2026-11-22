"""One explicitly reviewed <=60s console-only qualification, no native solve."""
import argparse
import json
import os
from pathlib import Path
import shutil
import time
from types import SimpleNamespace
import tomllib
import run as native
ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('julia','depot','output','preflight'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--preflight-sha256',required=True);args=parser.parse_args()
    start=time.monotonic();output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    receipt=dict(accepted=False,phase='TiN-native-v2-console-smoke',nonlinear_solves=0)
    try:
        pins=native.verify();receipt['sources']=pins
        gate=native.reference(dict(path=str(args.preflight.resolve()),sha256=args.preflight_sha256))
        if (gate['schema']!='TiN-native-v2-smoke-preflight-v1' or gate['status']!='review_passed' or
            gate['sources']!=pins or gate['julia']!={'path':str(args.julia.resolve()),'sha256':native.sha(args.julia.resolve())} or
            gate['depot']!=str(args.depot.resolve())):raise ValueError('Missing exact independent smoke preflight')
        if shutil.disk_usage(output).free<1024**3+64*1024**2:raise RuntimeError('Initial disk/output reserve')
        p=native.load('smoke_public_runner',ROOT.parent/'public-panel-audit-v1/run.py')
        observer=p.load('smoke_clock',ROOT.parent/'isome-reference/run_reference.py');owned=p.load('smoke_owned',ROOT.parent/'portable-kernel/run.py')
        env={k:v for k,v in os.environ.items() if not k.startswith(('LD_','DYLD_','PYTHON','JULIA_'))}
        env.update(JULIA_DEPOT_PATH=str(args.depot.resolve()),JULIA_LOAD_PATH='@:@stdlib',JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',JULIA_PKG_OFFLINE='true',JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
        phase=output/'console';phase.mkdir()
        supervisor=SimpleNamespace(stop_owned=owned.stop_owned,disk_bytes=lambda unused:owned.disk_bytes(output))
        command=[str(args.julia.resolve()),'--startup-file=no','--history-file=no','--compiled-modules=no','--project='+str(ROOT.parent/'current-scalar-v1/env'),str(ROOT/'smoke.jl'),str(phase)]
        receipt['command']=command;remaining=60-(time.monotonic()-start)
        if remaining<35:raise TimeoutError('Smoke preflight exhausted complete reserve')
        p.execute(command,phase,env,observer,supervisor,receipt,remaining)
        data=tomllib.loads((phase/'SMOKE.toml').read_text())
        if (data['status']!='passed' or data['pid']!=receipt['pid'] or data['nonlinear_solves']!=0 or
            any(data[k] is not True for k in ('old_failure_reproduced','native_initialization_passed','arguments_unchanged','arrays_unchanged'))):raise ValueError('Native console regression incomplete')
        if 'warning' in (phase/'console.log').read_text().lower():raise ValueError('Smoke warning')
        if native.verify()!=pins or time.monotonic()-start>55:raise ValueError('Smoke final pins/deadline')
        receipt['accepted']=True;receipt['smoke']=data
        native.smoke_gate(receipt,output,args.julia.resolve(),pins)
    except BaseException as error:receipt['accepted']=False;receipt['failure']=repr(error);raise
    finally:
        receipt['whole_wall_before_receipt_seconds']=time.monotonic()-start
        (output/'PROCESS.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
