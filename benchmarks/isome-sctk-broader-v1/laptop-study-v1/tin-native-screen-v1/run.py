"""Two420-second owned native children; whole900-second root supervision required."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
from types import SimpleNamespace
import tomllib
ROOT=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

def reference(value):
    if set(value)!={'path','sha256'} or sha(value['path'])!=value['sha256']:raise ValueError('Stale evidence')
    return json.loads(Path(value['path']).read_text())

def verify():
    pins=json.loads((ROOT/'SOURCES.json').read_text())
    if not all(sha(path)==digest for path,digest in pins.items()):raise ValueError('Changed runtime/source')
    return pins

def primary_gate(gate,primary,pins,reader):
    if (gate['schema']!='TiN-native-independent-preflight-v1' or gate['status']!='review_passed' or
        gate['native_sources']!=pins):raise ValueError('Missing independent native preflight')
    process=reference(gate['primary_process']);reference(gate['primary_review'])
    if Path(gate['primary_process']['path'])!=primary/'PROCESS.json':raise ValueError('Foreign primary process')
    expected=json.loads((ROOT.parent/'tin-screen-v1/SOURCES.json').read_text())
    if (process.get('accepted') is not True or process.get('sources')!=expected or
        process.get('phase')!='TiN-fixed-screen' or process.get('returncode')!=0 or not process.get('cleanup')):
        raise ValueError('Primary process not qualified')
    report=reader.material(primary/'panel')
    if report['cases'][0]['qualified_control_bracket_K'] is None:raise ValueError('Primary finite controls unresolved')
    runtime=tomllib.loads((primary/'panel/RUNTIME.toml').read_text())
    if process['pid']!=runtime['pid']:raise ValueError('Primary PID mismatch')
    return report

def admit_batch(elapsed):
    if elapsed+420+20>900:raise TimeoutError('No complete point and readback reserve')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('julia','depot','output','primary','preflight'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--preflight-sha256',required=True);args=parser.parse_args()
    # Absolute start precedes proof imports/scans; root's external900-second cap covers all.
    import time
    start=time.monotonic();wall_start=time.time();output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    receipt=dict(accepted=False,phase='TiN-native-solver-level',points=[],limits=dict(whole_seconds=900,point_seconds=420,output_bytes=64*1024**2,free_disk_bytes=1024**3,memory_enforced=False))
    try:
        pins=verify();receipt['sources']=pins
        p=load('native_public_runner',ROOT.parent/'public-panel-audit-v1/run.py')
        observer=p.load('native_clock',ROOT.parent/'isome-reference/run_reference.py');continuous=observer.clock()
        elapsed=lambda:max(time.monotonic()-start,time.time()-wall_start,observer.clock()-continuous)
        reader=load('native_readback',ROOT/'read_results.py');primary_reader=load('native_primary_reader',ROOT.parent/'tin-screen-v1/read_results.py')
        gate=reference(dict(path=str(args.preflight.resolve()),sha256=args.preflight_sha256))
        receipt['primary']=primary_gate(gate,args.primary.resolve(),pins,primary_reader)
        if (gate['julia']!={'path':str(args.julia.resolve()),'sha256':sha(args.julia.resolve())} or
            gate['depot']!=str(args.depot.resolve())):raise ValueError('Unreviewed runtime arguments')
        expected_primary=[str(args.julia.resolve()),'--startup-file=no','--history-file=no','--compiled-modules=no','--project='+str(ROOT.parent/'current-scalar-v1/env'),str(ROOT.parent/'tin-screen-v1/search.jl'),str(args.primary.resolve()/'panel')]
        if reference(gate['primary_process'])['command']!=expected_primary:raise ValueError('Foreign primary command')
        if shutil.disk_usage(output).free<1024**3+64*1024**2:raise RuntimeError('Initial disk/output reserve')
        owned=p.load('native_owned',ROOT.parent/'portable-kernel/run.py')
        supervisor=SimpleNamespace(stop_owned=owned.stop_owned,disk_bytes=lambda unused:owned.disk_bytes(output))
        env={k:v for k,v in os.environ.items() if not k.startswith(('LD_','DYLD_','PYTHON','JULIA_'))}
        env.update(JULIA_DEPOT_PATH=str(args.depot.resolve()),JULIA_LOAD_PATH='@:@stdlib',JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',JULIA_PKG_OFFLINE='true',JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
        for index,t in enumerate((4.2,10.)):
            admit_batch(elapsed());phase=output/f'point-{index}';phase.mkdir();row=dict(temperature_K=t,accepted=False);receipt['points'].append(row)
            command=[str(args.julia.resolve()),'--startup-file=no','--history-file=no','--compiled-modules=no','--project='+str(ROOT.parent/'current-scalar-v1/env'),str(ROOT/'driver.jl'),str(t),str(phase)]
            row['command']=command
            try:
                p.execute(command,phase,env,observer,supervisor,row,420)
                data=tomllib.loads((phase/'POINT.toml').read_text())
                if row['pid']!=data['pid'] or row['pid']!=data['runtime']['pid']:raise ValueError('Native runtime PID')
                if 'warning' in (phase/'console.log').read_text().lower():raise ValueError('Import/native console warning')
                row['audit']=reader.point(phase,t);row['accepted']=True
            finally:(phase/'PROCESS.json').write_text(json.dumps(row,indent=2,allow_nan=False)+'\n')
        if verify()!=pins or elapsed()>890:raise ValueError('Final pins/deadline reserve')
        receipt['accepted']=True
    except BaseException as error:receipt['failure']=repr(error);raise
    finally:
        receipt['whole_wall_before_receipt_seconds']=time.monotonic()-start
        (output/'PROCESS.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print(json.dumps(receipt,indent=2,allow_nan=False))

if __name__=='__main__':main()
