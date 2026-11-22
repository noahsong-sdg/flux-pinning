"""Reconstruct exact follow-up evidence; prior panel labels remain untouched."""
import importlib.util
import math
from pathlib import Path
import tomllib
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('original_panel_reader',ROOT.parent/'public-panel-audit-v1/saved_reader.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
SETTINGS=((200,20.),(400,20.),(200,40.),(400,40.),(200,80.),(400,80.))
read=p.read;require=p.require


def case(directory,mi,setting):
    row=read(directory/'CASE.toml');count,factor=SETTINGS[setting-1];mu=p.MUS[mi-1];omega,ad=p.physical('V3Si',count)
    require((row['material'],row['mu_AD'],row['grid_points'],row['cutoff_factor'])==('V3Si',mu,count,factor),'Foreign follow-up case')
    require(math.isclose(row['AD_K'],ad(mu),rel_tol=1e-11) and math.isclose(row['raw_omega_max_meV'],omega,rel_tol=1e-14) and
        math.isclose(row['cutoff_meV'],factor*omega,rel_tol=1e-14) and math.isclose(row['mu_ME'],mu/(1-mu*math.log(factor)),rel_tol=1e-14),'Physical/cutoff join')
    if row['status']!='resolved_numerical_candidate':return None
    low,high=max(.1,.5*row['AD_K']),max(.1,2*row['AD_K']);points=row['points'];require(2<=len(points)<=14,'Point count')
    for i,point in enumerate(points):
        t=low if i==0 else high if i==1 else (low+high)/2;n=math.ceil((row['cutoff_meV']/(math.pi*.08617333262*t)-1)/2)+1
        require(read(directory/f'point-{i:02d}.toml')==point and point['temperature_K']==t and point['n']==n and 1<=n<=4096 and
            math.isclose(point['last_frequency_meV'],(2*n-1)*math.pi*.08617333262*t,rel_tol=1e-12) and
            math.isfinite(point['normal_Z_min']) and point['normal_Z_min']>0 and 0<=point['eigenpair_residual']<1e-10 and
            math.isfinite(point['eigenvalue']) and abs(point['eigenvalue']-1)>1e-9,'Saved point/numerical gate')
        if i==0:require(point['eigenvalue']>1,'Unbracketed low')
        elif i==1:require(point['eigenvalue']<1,'Unbracketed high')
        elif point['eigenvalue']>1:low=t
        else:high=t
    ordered=sorted(points,key=lambda r:r['temperature_K'])
    require(all(a['eigenvalue']>=b['eigenvalue'] for a,b in zip(ordered,ordered[1:])) and high-low<=.05 and row['bracket_K']==[low,high],'Convergence/bracket join')
    return [low,high]


def reference(intervals):
    #20x is diagnostic; final convergence tests40/80x at BOTH grids.
    if len(intervals)!=6 or any(x is None for x in intervals[2:]):return None
    high=intervals[2:];gap=lambda a,b:max(0,a[0]-b[1],b[0]-a[1])
    if any(gap(intervals[a],intervals[b])>.10 for a,b in ((2,4),(3,5),(2,3),(4,5))):return None
    union=[min(x[0] for x in high),max(x[1] for x in high)]
    return union if union[1]-union[0]<=.25 else None


def material(output):
    output=Path(output);runtime=read(output/'RUNTIME.toml')
    expected=dict(julia='1.10.10',threads=1,blas_threads=1,driver_sha256=p.sha(ROOT/'search.jl'),panel_sha256=p.sha(ROOT.parent/'public-panel-audit-v1/panel.jl'),module_sha256=p.sha(ROOT.parent/'current-scalar-v1/vendor/IsoME/src/IsoME.jl'),material='V3Si-cutoff-followup',entrypoint=str(ROOT/'search.jl'),pid=runtime.get('pid'))
    require(type(runtime.get('pid')) is int and runtime['pid']>0 and runtime==expected,'Runtime/source binding')
    complete=read(output/'COMPLETE.toml');require(complete['expected_cases']==24 and complete['old_labels_changed'] is False,'Completion identity')
    rows=[];attempted=0
    for mi,mu in enumerate(p.MUS,1):
        intervals=[]
        for setting in range(1,7):
            directory=output/f'case-{mi}-{setting}'
            if not (directory/'CASE.toml').exists():intervals.append(None);continue
            intervals.append(case(directory,mi,setting));attempted+=1
        ref=reference(intervals)
        rows.append(dict(mu_AD=mu,all6_brackets_K=intervals,qualified_high_cutoff_bracket_K=ref,
            labels={str(t):p.label(ref,t) for t in (4.2,10.)}))
    require(attempted==complete['attempted_cases'],'Attempt count')
    return dict(material='V3Si',cases=rows,attempted=attempted,expected=24,old10_20_labels_unchanged=True,
        scope='same scalar model/previously exposed input; high-cutoff numerical follow-up, no experimental truth')
