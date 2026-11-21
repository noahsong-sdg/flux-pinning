"""Independent saved-data reader. No controller or solver is imported."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import tomllib

ROOT=Path(__file__).resolve().parent


def load_reader():
    path=ROOT.parent/'matched-reuse-v1/compare.py'
    spec=importlib.util.spec_from_file_location('qualified_saved_comparison',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def need(value,message):
    if not value: raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_request(output,arm,index,package,result,kind):
    point=output/arm/f'point-{index:02d}'
    request=tomllib.loads((point/'request.toml').read_text())
    complete=tomllib.loads((point/'complete.toml').read_text())
    runtime=tomllib.loads((point/'runtime.toml').read_text())
    command=result['command']
    need(len(command)==7,'Unrecognized worker command')
    script='fixture.jl' if kind=='fixture' else 'server.jl'
    need(command[1:3]==['--startup-file=no','--history-file=no'],'Startup flags')
    need(Path(command[4]).name==script and Path(command[4]).parent.name=='persistent-v1','Actual worker entrypoint')
    need(result['entrypoint_sha256']==digest(ROOT/script),'Entrypoint receipt source')
    recorded_package,recorded_arm=Path(command[5]),Path(command[6])
    need(command[3]=='--project='+str(recorded_package/'env'),'Project binding')
    need(recorded_package.name=='cached' and recorded_package.parent.name=='study','Package layout')
    need(recorded_arm.parent==recorded_package.parent.parent and recorded_arm.name==arm,'Arm layout')
    expected={'sequence':index+1,'temperature_K':result['points'][index]['temperature_K'],
              'destination':str(recorded_arm/f'point-{index:02d}'),
              'spectrum':str(recorded_package/'inputs/nb-a2f-mev.dat')}
    need(request==expected,'Request identity')
    ready=tomllib.loads((output/arm/'ready.toml').read_text())
    need(ready['sequence']==0 and ready['execution_kind']==kind,'Ready identity')
    expected_complete={k:expected[k] for k in ('sequence','temperature_K','destination')}
    expected_complete.update(worker_pid=ready['worker_pid'],request_sha256=digest(point/'request.toml'))
    need(complete==expected_complete,'Completion identity')
    need(runtime['worker_pid']==ready['worker_pid'] and runtime['sequence']==index+1,'PID/sequence binding')
    for record in (ready,runtime):
        need(record['julia']=='1.10.10' and record['julia_threads']==record['blas_threads']==1,'Runtime mismatch')
        need(record['execution_kind']==kind and record['server_sha256']==digest(ROOT/'server.jl'),'Worker kind/source')
        need(record['entrypoint_path']==command[4] and record['entrypoint_sha256']==digest(ROOT/script),'Entrypoint runtime binding')
        need(record['server_path']==str(Path(command[4]).parent/'server.jl'),'Server runtime path')
        module='vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl'
        need(record['isome_module_sha256']==digest(package/module),'Module hash')
        need(record['isome_path']==str(recorded_package/module),'Module path')
        need(record['algorithm_variant']=='exact-scalar-reuse-v1','Variant identity')
        need(record['cache_sha256']==digest(package/'variant/cached_kernel.jl'),'Cache source')
        need(record['loader_sha256']==digest(package/'variant/load_solver.jl'),'Loader source')
        body=load_reader().expected_generated(package)
        need(record['generated_solver_sha256']==hashlib.sha256(body).hexdigest(),'Generated identity')
    need((point/'generated_solver.jl').read_bytes()==body,'Generated function')
    for filename,groups in [('parsed.toml',('parser_arguments','solver_arguments')),('raw.toml',('arguments_after',))]:
        data=tomllib.loads((point/filename).read_text())
        for group in groups:
            need(data[group]['a2f_file']==expected['spectrum'] and data[group]['outdir']==expected['destination'],'Actual input binding')
    return point


def audit_package(package):
    manifest=json.loads((package/'INPUTS.json').read_text())
    for name,item in manifest['files'].items():
        need(digest(package/name)==item['sha256'],'Package source drift: '+name)
    need(digest(package/'EXPECTED_PARAMETERS.json')==manifest['expected_parameters_sha256'],'Parameter reference drift')


def inspect_fixture(output):
    package=output/'study/cached'
    result=json.loads((output/'fixture/RESULT.json').read_text())
    need(result['status']=='fixture_completed' and result['execution_kind']=='fixture','Fixture status')
    audit_package(package)
    need(result['input_manifest_sha256']==digest(package/'INPUTS.json'),'Fixture manifest binding')
    need(result['controller_sha256']==digest(ROOT/'session.py'),'Fixture controller binding')
    need(len(result['points'])==3,'Fixture count')
    expected=json.loads((package/'EXPECTED_PARAMETERS.json').read_text())
    snapshots=[]
    for index,t in enumerate((10.,16.,10.)):
        need(result['points'][index]['temperature_K']==t,'Fixture temperature')
        point=audit_request(output,'fixture',index,package,result,'fixture')
        fresh=tomllib.loads((point/'fresh.toml').read_text())
        need(fresh['parameters']==expected,'Fresh parser state')
        need(not fresh['console_had_poison'],'Leaked console state')
        raw=tomllib.loads((point/'raw.toml').read_text())
        need(raw['kind']=='fixture' and raw['parameters_after']['mu']==-123. and raw['parameters_after']['N_it']==1,'Fixture mutation was not exercised')
        snapshots.append(fresh)
    need(snapshots[0]==snapshots[2],'Repeated-context reset')
    need(len({x['worker_pid'] for x in snapshots})==1,'Multiple fixture workers')
    need(all(x['first_frequency']!=-999. and x['first_coupling']!=-999. for x in snapshots),'Leaked material array')
    return {'accepted':True,'scope':'kernel-free reset fixture only','points':3,'one_pid':True,'fresh_state':True}


def audit_isolated(output,index,package,result):
    point=output/'isolated'/f'point-{index:02d}'
    command=result['points'][index]['receipt']['command']
    need(len(command)==8,'Isolated point command')
    recorded_package=Path(command[4]).parent
    recorded_output=recorded_package.parent.parent
    need(recorded_package.name=='cached' and recorded_package.parent.name=='study','Isolated package layout')
    need(command[3]=='--project='+str(recorded_package/'env'),'Isolated project')
    need(Path(command[6])==recorded_output/'isolated'/f'point-{index:02d}','Isolated destination')
    need(command[7]==str(recorded_package/'inputs/nb-a2f-mev.dat'),'Isolated spectrum')
    need(float(command[5])==result['points'][index]['temperature_K'],'Isolated temperature')
    runtime=tomllib.loads((point/'runtime.toml').read_text())
    need(runtime['algorithm_variant']=='exact-scalar-reuse-v1','Isolated variant')
    for key,name in [('cache_sha256','cached_kernel.jl'),('loader_sha256','load_solver.jl')]:
        need(runtime[key]==digest(package/'variant'/name),'Isolated variant source')
    body=load_reader().expected_generated(package)
    need((point/'generated_solver.jl').read_bytes()==body,'Isolated generated function')
    need(runtime['generated_solver_sha256']==hashlib.sha256(body).hexdigest(),'Isolated generated identity')
    for filename,groups in [('parsed.toml',('parser_arguments','solver_arguments')),('raw.toml',('arguments_after',))]:
        data=tomllib.loads((point/filename).read_text())
        for group in groups:
            need(data[group]['a2f_file']==command[7] and data[group]['outdir']==command[6],'Isolated actual input binding')


def inspect(output):
    package=output/'study/cached'
    audit_package(package)
    paired=load_reader()
    reader=paired.load_reader()
    isolated=reader.inspect(output/'isolated',package)
    isolated_result=json.loads((output/'isolated/RESULT.json').read_text())
    for index in range(9): audit_isolated(output,index,package,isolated_result)
    result=json.loads((output/'persistent/RESULT.json').read_text())
    need(result['status']=='persistent_bracket_completed' and result['execution_kind']=='physics','Persistent status')
    need(result['input_manifest_sha256']==digest(package/'INPUTS.json'),'Manifest binding')
    need(result['controller_sha256']==digest(ROOT/'session.py'),'Session source')
    need(len(result['points'])==9,'Incomplete bisection')
    need(result['wall_seconds']<=1205,'Arm deadline')
    expected=json.loads((package/'EXPECTED_PARAMETERS.json').read_text())
    low,high=4.,16.
    for index,point_record in enumerate(result['points']):
        t=low if index==0 else high if index==1 else (low+high)/2
        need(point_record['temperature_K']==t,'Bisection sequence')
        need(point_record['wall_seconds']<=420,'Point deadline')
        point=audit_request(output,'persistent',index,package,result,'physics')
        status,n=reader.audit_point(point,t,expected,package)
        need(point_record['status']==status and point_record['iterations']==n,'Point receipt')
        need(isolated['points'][index]=={'temperature_K':t,'status':status,'iterations':n},'Isolated/persistent classification')
        other=output/'isolated'/f'point-{index:02d}'
        a,b=[tomllib.loads((p/'raw.toml').read_text()) for p in (other,point)]
        need(all(paired.same_scalar(a[k],b[k]) for k in ('z','gap_meV')),'Scalar bits changed')
        rows=[[line for line in (p/'trace.log').read_text().splitlines() if re.match(r'^\s*\|\s*\d+\s*\|',line)] for p in (other,point)]
        need(rows[0]==rows[1] and bool(rows[0]),'Printed rows changed')
        if index<2: need(status==('cold' if index==0 else 'hot'),'Initial bracket')
        elif status=='cold': low=t
        else: high=t
    need([low,high]==result['bracket_K']==[15.53125,15.625],'Frozen bracket')
    return {'accepted':True,'scope':'one paired operational scalar bracket','bracket_K':[low,high],
            'same_scalar_bits':True,'same_printed_rows':True,'one_persistent_pid':True,'full_nonlinear_vectors_saved':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    print(json.dumps(inspect_fixture(args.output) if args.fixture else inspect(args.output),indent=2))
