"""One public material, at most twelve cases plus matrix benchmark, 900s whole."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import threading
import time
import tomllib

ROOT=Path(__file__).resolve().parent


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def verify():
    reader=load('public_saved_reader',ROOT/'saved_reader.py');pins=json.loads((ROOT/'SOURCES.json').read_text())
    if not all(reader.sha(path)==digest for path,digest in pins.items()):raise ValueError('Changed source/input/runtime pins')
    return pins,reader


def qualification(directory):
    reliability=ROOT.parent/'reliability-v1';pins=json.loads((reliability/'SOURCES.json').read_text())
    reader=load('reliability_reader',reliability/'read_results.py');prior=json.loads((directory/'PROCESS.json').read_text())
    if (prior.get('accepted') is not True or prior.get('sources')!=pins or prior.get('phase')!='qualify'
        or prior.get('returncode')!=0 or not prior.get('cleanup')):raise ValueError('Missing successful matching derivative qualification')
    return reader.qualification(directory)


def execute(command,output,env,observer,supervisor,receipt,seconds=900):
    start=observer.clock();observations={'samples':0,'peak_sampled_descendant_rss_bytes':None,'errors':[]};stop=threading.Event()
    monitor=threading.Thread(target=observer.sample_descendants,args=(stop,observations),daemon=True)
    def check():
        if observer.clock()>=start+seconds-8:raise TimeoutError('Whole batch deadline/cleanup reserve')
        if supervisor.disk_bytes(output)>64*1024**2-65536:raise RuntimeError('Output threshold')
        if shutil.disk_usage(output).free<1024**3:raise RuntimeError('Disk floor')
    def cancel(signum,frame):raise KeyboardInterrupt('Cancelled')
    handlers={sig:signal.signal(sig,cancel) for sig in (signal.SIGINT,signal.SIGTERM)}
    monitor.start()
    try:
        check()
        with (output/'console.log').open('xb') as log:
            child=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            receipt['pid']=child.pid
            try:
                while True:
                    check()
                    if os.waitid(os.P_PID,child.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT) is not None:break
                    time.sleep(.05)
            finally:receipt['cleanup']=supervisor.stop_owned(child)
            receipt['returncode']=child.returncode
            if child.returncode:raise subprocess.CalledProcessError(child.returncode,command)
        check()
    finally:
        stop.set();monitor.join(timeout=3)
        for sig,handler in handlers.items():signal.signal(sig,handler)
        receipt.update(execution_wall_seconds=observer.clock()-start,advisory_memory=observations)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('phase',choices=('qualify','material'));parser.add_argument('--material',choices=('Al','SOC-Pb','Nb','V3Si'));parser.add_argument('--panel-qualification',type=Path)
    for name in ('julia','depot','output','qualification'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    if args.phase=='material' and (args.material is None or args.panel_qualification is None):parser.error('Material and panel qualification required')
    observer=load('public_observer',ROOT.parent/'isome-reference/run_reference.py');start=observer.clock();seconds=180 if args.phase=='qualify' else 900
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    receipt=dict(accepted=False,phase=args.phase,material=args.material,limits=dict(seconds=seconds,output_bytes=64*1024**2,free_disk_bytes=1024**3,memory_enforced=False))
    try:
        pins,reader=verify();receipt['sources']=pins;receipt['derivative_qualification']=qualification(args.qualification.resolve())
        supervisor=load('public_owned',ROOT.parent/'portable-kernel/run.py')
        if args.phase=='material':
            prior=json.loads((args.panel_qualification/'PROCESS.json').read_text())
            if prior.get('accepted') is not True or prior.get('sources')!=pins or prior.get('phase')!='qualify':raise ValueError('Stale/missing panel qualification')
            reader.qualification(args.panel_qualification/'panel')
        if shutil.disk_usage(output).free<1024**3+64*1024**2:raise RuntimeError('Initial disk/output admission')
        elapsed=observer.clock()-start
        if elapsed>=30:raise TimeoutError('Preflight exhausted startup allowance')
        env=dict(os.environ,JULIA_DEPOT_PATH=str(args.depot.resolve()),JULIA_LOAD_PATH='@:@stdlib',JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',JULIA_PKG_OFFLINE='true',JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
        command=[str(args.julia.resolve()),'--startup-file=no','--history-file=no','--compiled-modules=no','--project='+str(ROOT.parent/'current-scalar-v1/env'),str(ROOT/('qualify.jl' if args.phase=='qualify' else 'panel.jl'))]+([] if args.phase=='qualify' else [args.material])+[str(output/'panel')];receipt['command']=command
        execute(command,output,env,observer,supervisor,receipt,seconds-elapsed)
        audit=reader.qualification(output/'panel') if args.phase=='qualify' else reader.material(output/'panel',args.material);(output/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
        if observer.clock()-start>seconds:raise TimeoutError('Complete batch deadline')
        if verify()[0]!=pins:raise ValueError('Post-execution source drift')
        receipt['accepted']=True
    except BaseException as error:receipt['failure']=repr(error);raise
    finally:
        receipt['whole_wall_seconds']=observer.clock()-start;(output/'PROCESS.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
