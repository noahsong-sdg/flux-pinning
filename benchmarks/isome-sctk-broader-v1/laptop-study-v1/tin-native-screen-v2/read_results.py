"""Strict native trace classification; no Tc inference from NaN alone."""
import math
import hashlib
import struct
from bisect import bisect_right
from pathlib import Path
import re
import tomllib


def classify(data, trace, warnings, temperature):
    if (warnings.strip() or re.search(r'warning|self energy became|convergence not achieved',trace,re.I)):
        raise ValueError('Warning or native nonconvergence')
    if data['temperature_K']!=temperature or temperature not in (4.2,10.):
        raise ValueError('Foreign temperature')
    expected=dict(cDOS_flag=1,include_Weep=0,sparseSamplingTemp=2.,minGap=.01,conv_thr=1e-5,N_it=100000,min_it=15,nItFullCoul=10,flag_writeSelfEnergy=0,flag_figure=0,flag_acon=False)
    args=data['arguments_before']
    if any(args.get(k)!=v for k,v in expected.items()) or args.get('mixing_beta')!='native-NaN-sentinel' or args.get('a2f_Nef')!='native-NaN-sentinel':
        raise ValueError('Foreign native settings')
    if data['grid_points']!=200 or data['mu_AD']!=.1 or not math.isclose(data['mu_ME'],.1/(1-.1*math.log(10)),rel_tol=1e-14):
        raise ValueError('Foreign spectrum/Coulomb binding')
    z,gap=data['returned_Z0'],data['gap_meV']
    if not math.isfinite(z) or z<=0:
        raise ValueError('Invalid returned nonlinear Z0')
    if (data['arguments_unchanged'] is not True or data['spectrum_unchanged'] is not True or
        data['arguments_before']!=data['arguments_after']):
        # NaN sentinel equality is checked in Julia; Python dict NaNs require special handling below.
        raise ValueError('Mutated arguments/spectrum')
    cold=trace.count(f'Convergence achieved for T = {temperature} K')
    hot=trace.count(f'Temperature (T = {temperature} K) too high, gap value already smaller than 0.01 meV!')
    if cold+hot!=1:raise ValueError('Repeated/missing native termination')
    if cold and not hot and math.isfinite(gap) and gap>=.01:
        side='cold'
    elif hot and not cold and math.isnan(gap):
        side='hot'
    else:
        raise ValueError('No exclusive literal native termination')
    row=data['linear']
    if (row['temperature_K']!=temperature or not math.isfinite(row['eigenvalue']) or abs(row['eigenvalue']-1)<=1e-9 or
        not math.isfinite(row['eigenpair_residual']) or not 0<=row['eigenpair_residual']<1e-10 or
        not math.isfinite(row['normal_Z_min']) or row['normal_Z_min']<=0):
        raise ValueError('Invalid matched linearized control')
    return dict(side=side,temperature_K=temperature,nonlinear_Z0=z,
                native_linear_agreement=(row['eigenvalue']>1)==(side=='cold'),
                gap_meV=gap if math.isfinite(gap) else None,linear=row)


def point(path,temperature):
    path=Path(path);data=tomllib.loads((path/'POINT.toml').read_text())
    root=Path(__file__).resolve().parent;runtime=data['runtime'];hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    expected=dict(pid=data['pid'],entrypoint=str(root/'driver.jl'),julia='1.10.10',threads=1,blas_threads=1,
        driver_sha256=hashfile(root/'driver.jl'),panel_sha256=hashfile(root.parent/'public-panel-audit-v1/panel.jl'),
        module_sha256=hashfile(root.parent/'current-scalar-v1/vendor/IsoME/src/IsoME.jl'),material='TiN-native-fixed')
    if type(data['pid']) is not int or data['pid']<=0 or runtime!=expected:raise ValueError('Foreign native runtime/source')
    args=data['arguments_before'];raw=root.parent/'public-panel-audit-v1/nbn-followup-v1/TiN-prim-a2f-phdos.dat'
    if hashfile(raw)!='291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd':raise ValueError('Raw drift')
    rows=[list(map(float,line.split()[:2])) for line in raw.read_text().splitlines()[2:] if line.strip()]
    xr=[v[0]*4.13566553853599 for v in rows];yr=[v[1] for v in rows];cutoff=10*xr[-1]
    xbytes=(path/'omega.bin').read_bytes();ybytes=(path/'spectrum.bin').read_bytes()
    if len(xbytes)!=1600 or len(ybytes)!=1600 or hashlib.sha256(xbytes).hexdigest()!=data['omega_sha256'] or hashlib.sha256(ybytes).hexdigest()!=data['spectrum_sha256']:raise ValueError('Shared array hashes')
    x=struct.unpack('=200d',xbytes);y=struct.unpack('=200d',ybytes)
    for i,(frequency,alpha) in enumerate(zip(x,y)):
        expected_x=xr[0]+(xr[-1]-xr[0])*i/199
        j=max(0,min(len(xr)-2,bisect_right(xr,frequency)-1));expected_y=yr[j]+(yr[j+1]-yr[j])*(frequency-xr[j])/(xr[j+1]-xr[j])
        if not math.isclose(frequency,expected_x,rel_tol=2e-15,abs_tol=1e-14) or not math.isclose(alpha,expected_y,rel_tol=1e-12,abs_tol=1e-14):raise ValueError('Shared primary-grid reconstruction')
    if (data['cutoff_meV']!=cutoff or args['omega_c']!=cutoff or args['muc_AD']!=data['mu_AD'] or args['muc_ME']!=data['mu_ME'] or
        args['a2f_file']!=str(raw) or args['a2f_unit']!='THz' or args['outdir']!=str(path.resolve())):raise ValueError('Foreign native array/argument context')
    linear=tomllib.loads((path/'LINEAR.toml').read_text());n=math.ceil((cutoff/(math.pi*.08617333262*temperature)-1)/2)+1
    if linear!=data['linear'] or linear['n']!=n or not math.isclose(linear['last_frequency_meV'],(2*n-1)*math.pi*.08617333262*temperature,rel_tol=1e-12):raise ValueError('Saved linearized frequency/context join')
    # Canonicalize sentinel NaNs before comparing persisted arguments.
    normalize=lambda d:{k:('native-NaN-sentinel' if isinstance(v,float) and math.isnan(v) else v) for k,v in d.items()}
    data['arguments_before']=normalize(data['arguments_before']);data['arguments_after']=normalize(data['arguments_after'])
    return classify(data,(path/'trace.log').read_text(),(path/'warnings.log').read_text(),temperature)
