"""Saved evidence and frozen scalar decisions; never runs a solver."""
import hashlib
import json
import math
from pathlib import Path
import struct
import tomllib

ROOT=Path(__file__).resolve().parent
MUS=(.10,.08,.13,.15)
SETTINGS=((200,10.),(400,10.),(200,20.))


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return tomllib.loads(Path(path).read_text())
def require(ok,message):
    if not ok:raise ValueError(message)


def label(interval,screen):
    if interval is None:return 'unresolved'
    low,high=interval
    require(math.isfinite(low) and math.isfinite(high) and 0<low<=high,'Invalid interval')
    return 'escalate' if low>screen+.25 else 'exclude' if high<screen-.25 else 'boundary'


def reference(intervals):
    if len(intervals)!=3 or any(x is None for x in intervals):return None
    low=min(x[0] for x in intervals);high=max(x[1] for x in intervals)
    primary=intervals[0]
    gap=lambda x:max(0,primary[0]-x[1],x[0]-primary[1])
    return [low,high] if high-low<=.25 and all(gap(x)<=.10 for x in intervals[1:]) else None


def case(directory,material,mi,setting):
    row=read(directory/'CASE.toml');count,factor=SETTINGS[setting-1];mu=MUS[mi-1]
    require((row['material'],row['mu_AD'],row['grid_points'],row['cutoff_factor'])==(material,mu,count,factor),'Foreign case')
    require(math.isclose(row['mu_ME'],mu/(1-mu*math.log(factor)),rel_tol=1e-14) and
        math.isclose(row['cutoff_meV'],factor*row['raw_omega_max_meV'],rel_tol=1e-14),'Coulomb/cutoff mismatch')
    if row['status']!='resolved_numerical_candidate':return None,row
    ad=row['AD_K'];require(math.isfinite(ad) and ad>0,'Invalid AD')
    low,high=max(.1,.5*ad),max(.1,2*ad);points=row['points']
    require(2<=len(points)<=14,'Point count')
    for index,p in enumerate(points):
        require(read(directory/f'point-{index:02d}.toml')==p,'Saved point join')
        expected=low if index==0 else high if index==1 else (low+high)/2
        require(p['temperature_K']==expected and 1<=p['n']<=4096 and
            0<=p['eigenpair_residual']<1e-10 and p['normal_Z_min']>0 and
            math.isfinite(p['eigenvalue']) and abs(p['eigenvalue']-1)>1e-9,'Numerical/temperature gate')
        if index==0:require(p['eigenvalue']>1,'Unbracketed low')
        elif index==1:require(p['eigenvalue']<1,'Unbracketed high')
        elif p['eigenvalue']>1:low=expected
        else:high=expected
    ordered=sorted(points,key=lambda x:x['temperature_K'])
    require(all(a['eigenvalue']>=b['eigenvalue'] for a,b in zip(ordered,ordered[1:])),'Nonmonotone')
    require(row['bracket_K']==[low,high] and high-low<=.05,'Unresolved precision')
    return [low,high],row


def benchmark(output):
    path=output/'BENCHMARK.toml'
    if not path.exists():return {'qualified':False,'reason':'missing/failed benchmark'}
    row=read(path);n=row['n'];require(1<=n<=4096 and row['bitwise_equal'] is True,'Benchmark domain')
    require(len(row['repetitions'])==2,'Benchmark count');savings=[]
    for rep,item in enumerate(row['repetitions'],1):
        require(item['repetition']==rep,'Benchmark order');vectors=[]
        for name in ('native','cache'):
            evidence=item['vectors'][name];file=output/evidence['file']
            require(file.parent==output and file.name==f'{name}-{rep}.bin' and not file.is_symlink(),'Foreign vectors')
            raw=file.read_bytes();require(len(raw)==evidence['bytes']==16*n and sha(file)==evidence['sha256'],'Full vector SHA/size')
            require(all(math.isfinite(v) for v in struct.unpack('='+str(2*n)+'d',raw)),'Nonfinite vector')
            vectors.append(raw)
        require(vectors[0]==vectors[1],'Full vector bitwise mismatch')
        require(all(math.isfinite(item[k]) and item[k]>=0 for k in ('native_seconds','cache_seconds')),'Invalid timing')
        savings.append(item['native_seconds']-item['cache_seconds'])
    mean=sum(savings)/2
    return dict(qualified=True,mean_seconds_saved=mean,break_even_calls=row['cache_setup_seconds']/mean if mean>0 else None,
        caveat='two alternating repetitions; setup-inclusive whole process reported separately')


def material(output,expected):
    output=Path(output);runtime=read(output/'RUNTIME.toml')
    require(runtime==dict(julia='1.10.10',threads=1,driver_sha256=sha(ROOT/'panel.jl'),material=expected),'Runtime identity')
    manifest=json.loads((ROOT/'MANIFEST.json').read_text())
    selected=next(f for f in manifest['files'] if f['material']==expected)
    require(sha(ROOT/selected['path'])==selected['sha256'],'Raw drift')
    decisions=[];attempted=0
    for mi,mu in enumerate(MUS,1):
        intervals=[];ad=None
        for setting in range(1,4):
            directory=output/f'case-{mi}-{setting}'
            if not (directory/'CASE.toml').exists():intervals.append(None);continue
            interval,row=case(directory,expected,mi,setting);attempted+=1;intervals.append(interval)
            if setting==1:ad=row['AD_K']
        ref=reference(intervals)
        for screen in (4.2,10.):
            cheap=label([ad,ad],screen) if ad is not None and math.isfinite(ad) and ad>0 else 'unresolved'
            target=label(ref,screen)
            comparison=('false_exclusion' if (cheap,target)==('exclude','escalate') else
                'unnecessary_escalation' if (cheap,target)==('escalate','exclude') else
                'agreement' if cheap==target and cheap in ('exclude','escalate') else 'boundary_or_unresolved')
            decisions.append(dict(mu_AD=mu,screen_K=screen,AD=cheap,ME=target,comparison=comparison,reference_bracket_K=ref))
    return dict(material=expected,attempted_cases=attempted,expected_cases=12,decisions=decisions,
        matrix_benchmark=benchmark(output),preprocessing=read(output/'PREPROCESSING.toml'),
        label_scope='conditional on successful PROCESS qualification/source/cleanup gates',experimental_ground_truth=False,heldout=False)


def qualification(output):
    output=Path(output);row=read(output/'QUALIFIED.toml')
    require(row.get('accepted') is True and row.get('materials')==['Al','SOC-Pb','Nb','V3Si'],'Qualification coverage')
    for material in row['materials']:require(benchmark(output/material)['qualified'],'Unqualified full physical vectors')
    return dict(accepted=True,materials=row['materials'],scope='synthetic arithmetic and all4physical-grid full-vector equivalence')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=Path);parser.add_argument('material',choices=('Al','SOC-Pb','Nb','V3Si'));args=parser.parse_args()
    print(json.dumps(material(args.output,args.material),indent=2))
