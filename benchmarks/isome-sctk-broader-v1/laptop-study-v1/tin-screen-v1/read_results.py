"""Reconstruct exact follow-up evidence; prior panel labels remain untouched."""
import importlib.util
import math
from pathlib import Path
import tomllib
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('original_panel_reader',ROOT.parent/'public-panel-audit-v1/saved_reader.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
SETTINGS=((200,10.),(400,10.),(200,20.))
read=p.read;require=p.require


RAW=ROOT.parent/'public-panel-audit-v1/nbn-followup-v1/TiN-prim-a2f-phdos.dat'
RAW_SHA='291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd'
THZ_MEV=4.13566553853599

def parsed():
    require(RAW.stat().st_size==49049 and p.sha(RAW)==RAW_SHA,'Raw identity')
    lines=RAW.read_text().splitlines();require(lines[0].split()==['#E','(THz)','a^2F','PhDOS','(st/THz)'],'Ordered units/columns')
    rows=[list(map(float,line.split())) for line in lines[1:] if line.strip()]
    require(len(rows)==1000 and all(len(row)==3 and all(math.isfinite(v) for v in row) for row in rows),'Rows/finite values')
    require(rows[0][0:2]==[0.,0.] and rows[1][0]>0 and rows[1][1]==0 and all(a[0]<b[0] for a,b in zip(rows,rows[1:])) and all(row[1]>=0 for row in rows),'Positive/zero-row policy')
    return [row[0]*THZ_MEV for row in rows[1:]],[row[1] for row in rows[1:]]


def physical(count):
    from bisect import bisect_right
    x,y=parsed();grid=[x[0]+(x[-1]-x[0])*i/(count-1) for i in range(count)];values=[]
    for t in grid:
        j=max(0,min(len(x)-2,bisect_right(x,t)-1));values.append(y[j]+(y[j+1]-y[j])*(t-x[j])/(x[j+1]-x[j]))
    trap=lambda v:sum((grid[i+1]-grid[i])*(v[i]+v[i+1])/2 for i in range(count-1))
    lam=2*trap([v/t for t,v in zip(grid,values)]);logw=math.exp(2/lam*trap([v*math.log(t)/t for t,v in zip(grid,values)]));second=math.sqrt(2/lam*trap([v*t for t,v in zip(grid,values)]))
    def ad(mu):
        f1=(1+(lam/(2.46*(1+3.8*mu)))**1.5)**(1/3);f2=1+(second/logw-1)*lam*lam/(lam*lam+(1.82*(1+6.3*mu)*second/logw)**2)
        return f1*f2*logw/1.2*math.exp(-1.04*(1+lam)/(lam-mu-.62*lam*mu))/.08617333262
    return x[-1],ad


def case(directory,mi,setting):
    row=read(directory/'CASE.toml');count,factor=SETTINGS[setting-1];mu=p.MUS[mi-1];omega,ad=physical(count)
    require((row['material'],row['mu_AD'],row['grid_points'],row['cutoff_factor'])==('TiN',mu,count,factor),'Foreign follow-up case')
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
    return p.reference(intervals)


def input_descriptor(output):
    x,y=parsed()
    expected=dict(raw_sha256=RAW_SHA,raw_bytes=49049,THz_to_meV=THZ_MEV,raw_rows=1000,positive_rows=999,
        first_positive_meV=x[0],raw_omega_max_meV=x[-1],zero_row_omitted=True,amplitude_scale=1.,outside_support='zero')
    require(read(Path(output)/'INPUT.toml')==expected,'TiN saved input/domain join')
    return expected


def material(output):
    output=Path(output);runtime=read(output/'RUNTIME.toml')
    expected=dict(julia='1.10.10',threads=1,blas_threads=1,driver_sha256=p.sha(ROOT/'search.jl'),panel_sha256=p.sha(ROOT.parent/'public-panel-audit-v1/panel.jl'),module_sha256=p.sha(ROOT.parent/'current-scalar-v1/vendor/IsoME/src/IsoME.jl'),material='TiN-fixed-screen',entrypoint=str(ROOT/'search.jl'),pid=runtime.get('pid'))
    require(type(runtime.get('pid')) is int and runtime['pid']>0 and runtime==expected,'Runtime/source binding')
    descriptor=input_descriptor(output);complete=read(output/'COMPLETE.toml');require(complete['expected_cases']==12 and complete['nonlinear_solves']==0,'Completion identity')
    rows=[];decisions=[];attempted=0
    for mi,mu in enumerate(p.MUS,1):
        intervals=[]
        for setting in range(1,4):
            directory=output/f'case-{mi}-{setting}'
            if not (directory/'CASE.toml').exists():intervals.append(None);continue
            intervals.append(case(directory,mi,setting));attempted+=1
        ref=reference(intervals)
        ad_path=output/f'case-{mi}-1/CASE.toml';ad=read(ad_path)['AD_K'] if ad_path.exists() else None
        ad_labels={str(t):p.label([ad,ad],t) if ad is not None and math.isfinite(ad) and ad>0 else 'unresolved' for t in (4.2,10.)}
        labels={str(t):p.label(ref,t) for t in (4.2,10.)}
        comparisons={key:('false_exclusion' if (ad_labels[key],labels[key])==('exclude','escalate') else 'unnecessary_escalation' if (ad_labels[key],labels[key])==('escalate','exclude') else 'agreement' if ad_labels[key]==labels[key] and labels[key] in ('exclude','escalate') else 'boundary_or_unresolved') for key in labels}
        for t in (4.2,10.):decisions.append(dict(mu_AD=mu,screen_K=t,AD=ad_labels[str(t)],ME=labels[str(t)],comparison=comparisons[str(t)],reference_bracket_K=ref))
        rows.append(dict(mu_AD=mu,official_AD_K=ad,AD_labels=ad_labels,AD_ME_comparison=comparisons,all3_brackets_K=intervals,qualified_control_bracket_K=ref,labels=labels))
    require(attempted==complete['attempted_cases'],'Attempt count')
    return dict(material='TiN',cases=rows,decisions=decisions,input=descriptor,attempted=attempted,expected=12,prior_panel_unchanged=True,
        scope='new producer/previously unused ME material; approximate paper parameters exposed, not blinded; no experimental truth or agent benefit')
