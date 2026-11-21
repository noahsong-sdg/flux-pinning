"""Run a reset fixture or one bounded isolated/persistent cached Nb pair."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import signal
import tempfile
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify():
    reference=load('pinned_reference',STUDY/'isome-reference/run_reference.py')
    sources=json.loads((ROOT/'SOURCES.json').read_text())
    for name,digest in sources.items():
        if reference.sha(ROOT/name)!=digest: raise ValueError('Changed source: '+name)
    previous=load('qualified_pair',STUDY/'matched-reuse-v1/run.py')
    previous.verify()
    return sources,reference,previous


def prepare(study,previous):
    study.mkdir()
    # The previous builder is unchanged. Discard only our unused temporary baseline copy.
    with tempfile.TemporaryDirectory(prefix='nb-persistent-preparation-') as directory:
        temporary=Path(directory)/'study'
        previous.prepare(temporary)
        shutil.copytree(temporary/'cached',study/'cached')
        shutil.copytree(temporary/'portable-kernel',study/'portable-kernel')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=('qualify','benchmark'),required=True)
    parser.add_argument('--julia',required=True)
    parser.add_argument('--depot',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    sources,reference,previous=verify()
    if shutil.disk_usage(ROOT).free<1024**3: raise RuntimeError('Less than 1 GiB available')
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    start=reference.clock()
    seconds=180 if args.phase=='qualify' else 2400
    result={'status':'failed','phase':args.phase,'sources':sources,'arms':[],'memory_enforced':False}
    supervisor=load('owned_supervisor',STUDY/'portable-kernel/run.py')
    supervisor.time=SimpleNamespace(monotonic=reference.clock,sleep=time.sleep)
    def cancel(signum,frame):
        raise KeyboardInterrupt('Cancelled by signal '+str(signum))
    handlers={sig:signal.signal(sig,cancel) for sig in (signal.SIGINT,signal.SIGTERM)}
    try:
        before=reference.clock()
        prepare(output/'study',previous)
        result['preparation_seconds']=reference.clock()-before
        package=output/'study/cached'
        session=load('persistent_session',ROOT/'session.py')
        if args.phase=='qualify':
            session.run_session(package,args,output/'fixture',output,reference,supervisor,fixture=True)
            audit=load('saved_reader',ROOT/'read_results.py').inspect_fixture(output)
        else:
            for arm in ('isolated','persistent'):
                if reference.clock()+1200>start+seconds: raise TimeoutError('Insufficient full-arm reserve')
                before=reference.clock()
                if arm=='isolated': previous.run_arm(package,args,output/arm)
                else: session.run_session(package,args,output/arm,output,reference,supervisor)
                result['arms'].append({'arm':arm,'wall_seconds':reference.clock()-before})
            before=reference.clock()
            audit=load('saved_reader',ROOT/'read_results.py').inspect(output)
            result['reader_seconds']=reference.clock()-before
        (output/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
        if verify()[0]!=sources: raise ValueError('Sources changed during execution')
        supervisor.check_limits(start+seconds,output)
        result['status']='reset_fixture_passed' if args.phase=='qualify' else 'matched_persistent_bracket_passed'
    except BaseException as error:
        result['failure']=repr(error)
        raise
    finally:
        for sig,handler in handlers.items(): signal.signal(sig,handler)
        result['wall_seconds']=reference.clock()-start
        result['output_bytes_before_receipt']=supervisor.disk_bytes(output)
        (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
