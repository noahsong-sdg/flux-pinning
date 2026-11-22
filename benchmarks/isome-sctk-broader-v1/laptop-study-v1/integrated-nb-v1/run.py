"""Bounded current-v2 scalar qualification and paired material run."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import threading
import time
import tomllib

ROOT=Path(__file__).resolve().parent


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify():
    reader=load('current_reader',ROOT/'read_results.py')
    pins=json.loads((ROOT/'SOURCES.json').read_text())
    for name,digest in pins.items():
        if reader.sha(ROOT/name)!=digest:
            raise ValueError('Changed source: '+name)
    return pins,reader


def limits(reference,supervisor,deadline,shared):
    if reference.clock()>=deadline: raise TimeoutError('Deadline')
    if supervisor.disk_bytes(shared)>64*1024**2-65536: raise RuntimeError('Output disk threshold')
    if shutil.disk_usage(shared).free<1024**3: raise RuntimeError('Free disk reserve')


def execute(phase,output,args,shared,reference,supervisor):
    output.mkdir()
    seconds=180 if phase=='qualify' else 1200
    start=reference.clock()
    receipt={'accepted':False,'phase':phase,'limits':{'seconds':seconds,'point_seconds':420,
        'output_bytes':64*1024**2,'free_bytes':1024**3,'memory_enforced':False}}
    observations={'samples':0,'peak_sampled_descendant_rss_bytes':None,'errors':[]}
    stop=threading.Event()
    monitor=threading.Thread(target=reference.sample_descendants,args=(stop,observations),daemon=True)
    env=dict(os.environ,JULIA_DEPOT_PATH=str(args.depot),JULIA_LOAD_PATH='@:@stdlib',
        JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',JULIA_PKG_OFFLINE='true',
        JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
    command=[str(args.julia),'--startup-file=no','--history-file=no','--compiled-modules=no',
             '--project='+str(ROOT/'env'),str(ROOT/'driver.jl'),phase,str(output)]
    if phase!='qualify': command.append(str(args.qualification))
    receipt['command']=command
    baseline=resource.getrusage(resource.RUSAGE_CHILDREN)
    monitor.start()
    try:
        limits(reference,supervisor,start+seconds,shared)
        with (output/'console.log').open('xb') as log:
            child=subprocess.Popen(command,cwd=ROOT,env=env,stdin=subprocess.PIPE,
                stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            receipt['pid']=child.pid
            point_start,last_point=start,0
            try:
                while True:
                    limits(reference,supervisor,start+seconds,shared)
                    if phase!='qualify':
                        if reference.clock()>=point_start+420: raise TimeoutError('Point deadline')
                        count=len(list(output.glob('point-*/started.toml')))
                        if count>last_point:
                            if count!=last_point+1 or count>9: raise ValueError('Point sequence')
                            marker=tomllib.loads((output/f'point-{count-1:02d}/started.toml').read_text())
                            if marker['sequence']!=count: raise ValueError('Point marker identity')
                            if reference.clock()+420>start+seconds:
                                raise TimeoutError('Insufficient full-point reserve')
                            # First point includes startup. Later points start at observed transition.
                            if count>1: point_start=reference.clock()
                            last_point=count
                            child.stdin.write(('GO '+str(count)+'\n').encode());child.stdin.flush()
                        if reference.clock()>=point_start+420: raise TimeoutError('Point deadline')
                    if os.waitid(os.P_PID,child.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT) is not None: break
                    time.sleep(.05)
            finally:
                receipt['cleanup']=supervisor.stop_owned(child)
                try: child.stdin.close()
                except BrokenPipeError: pass
            receipt['returncode']=child.returncode
            if child.returncode: raise subprocess.CalledProcessError(child.returncode,command)
        limits(reference,supervisor,start+seconds,shared)
        receipt['accepted']=True
    except BaseException as error:
        receipt['failure']=repr(error)
        raise
    finally:
        stop.set();monitor.join(timeout=3)
        usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        receipt.update(wall_seconds=reference.clock()-start,advisory_memory=observations,
            child_cpu_seconds=usage.ru_utime+usage.ru_stime-baseline.ru_utime-baseline.ru_stime,
            individual_child_highwater_raw_cumulative=usage.ru_maxrss)
        (output/'PROCESS.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('qualify','benchmark'),required=True)
    parser.add_argument('--julia',type=Path,required=True)
    parser.add_argument('--depot',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--qualification',type=Path)
    args=parser.parse_args()
    args.julia,args.depot,args.output=args.julia.resolve(),args.depot.resolve(),args.output.resolve()
    pins,reader=verify()
    if args.phase=='benchmark':
        if args.qualification is None: parser.error('Qualification required')
        args.qualification=args.qualification.resolve()
        reader.qualification(args.qualification)
    args.output.mkdir(parents=True,exist_ok=False)
    reference=load('clock_memory',ROOT.parent/'isome-reference/run_reference.py')
    supervisor=load('process_cleanup',ROOT.parent/'portable-kernel/run.py')
    start=reference.clock();seconds=180 if args.phase=='qualify' else 2400
    result={'accepted':False,'phase':args.phase,'sources':pins,'arms':[]}
    def cancel(signum,frame): raise KeyboardInterrupt('Cancelled by signal '+str(signum))
    handlers={sig:signal.signal(sig,cancel) for sig in (signal.SIGINT,signal.SIGTERM)}
    try:
        for arm in (('qualify',) if args.phase=='qualify' else ('original','cached')):
            limits(reference,supervisor,start+seconds,args.output)
            if args.phase=='benchmark' and reference.clock()+1200>start+seconds:
                raise TimeoutError('Insufficient full-arm reserve')
            result['arms'].append(execute(arm,args.output/arm,args,args.output,reference,supervisor))
        audit=reader.qualification(args.output/'qualify', complete=False) if args.phase=='qualify' else reader.inspect(args.output,args.qualification)
        (args.output/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
        if verify()[0]!=pins: raise ValueError('Sources changed')
        limits(reference,supervisor,start+seconds,args.output)
        result['accepted']=True
    except BaseException as error:
        result['failure']=repr(error)
        raise
    finally:
        for sig,handler in handlers.items(): signal.signal(sig,handler)
        result.update(wall_seconds=reference.clock()-start,logical_bytes=supervisor.disk_bytes(args.output))
        (args.output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
