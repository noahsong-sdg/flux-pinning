import copy
import math
from pathlib import Path
import tempfile
import unittest
import json
from types import SimpleNamespace
from unittest.mock import patch
import hashlib
import struct
from bisect import bisect_right
import read_results as r
import run

class Tests(unittest.TestCase):
    def row(self,t):
        args=dict(cDOS_flag=1,include_Weep=0,sparseSamplingTemp=2.,minGap=.01,conv_thr=1e-5,N_it=100000,min_it=15,nItFullCoul=10,flag_writeSelfEnergy=0,flag_figure=0,flag_acon=False,mixing_beta='native-NaN-sentinel',a2f_Nef='native-NaN-sentinel')
        return dict(temperature_K=t,returned_Z0=1.5,gap_meV=.4 if t==4.2 else math.nan,arguments_unchanged=True,spectrum_unchanged=True,arguments_before=args,arguments_after=copy.deepcopy(args),grid_points=200,mu_AD=.1,mu_ME=.1/(1-.1*math.log(10)),linear=dict(temperature_K=t,eigenvalue=1.2 if t==4.2 else .8,eigenpair_residual=1e-14,normal_Z_min=1.1))
    def trace(self,t):
        return f'Convergence achieved for T = {t} K' if t==4.2 else f'Temperature (T = {t} K) too high, gap value already smaller than 0.01 meV!'
    def test_exact_cold_hot_classification(self):
        for t in (4.2,10.):self.assertEqual(r.classify(self.row(t),self.trace(t),'',t)['side'],'cold' if t==4.2 else 'hot')
    def test_both_temperatures_can_be_hot_or_cold_and_disagreement_is_retained(self):
        for t in (4.2,10.):
            for cold in (False,True):
                row=self.row(t);row['gap_meV']=.4 if cold else math.nan
                trace=f'Convergence achieved for T = {t} K' if cold else f'Temperature (T = {t} K) too high, gap value already smaller than 0.01 meV!'
                result=r.classify(row,trace,'',t)
                self.assertEqual(result['side'],'cold' if cold else 'hot')
                self.assertEqual(result['native_linear_agreement'],(row['linear']['eigenvalue']>1)==cold)
    def test_nan_alone_or_wrong_trace_rejected(self):
        for trace in ('','Convergence not achieved within 100000 iterations','Self energy became NaN at T = 10.0 K'):
            with self.assertRaises(ValueError):r.classify(self.row(10.),trace,'',10.)
    def test_warning_nonfinite_or_foreign_settings(self):
        for key,value in [('returned_Z0',math.nan),('gap_meV',.001),('arguments_unchanged',False),('mu_AD',.2),('grid_points',400)]:
            row=self.row(4.2);row[key]=value
            with self.assertRaises(ValueError):r.classify(row,self.trace(4.2),'',4.2)
        with self.assertRaises(ValueError):r.classify(self.row(4.2),self.trace(4.2),'warning',4.2)
        row=self.row(4.2);row['arguments_before']['N_it']=12
        with self.assertRaises(ValueError):r.classify(row,self.trace(4.2),'',4.2)
    def test_linear_gate_and_input_mutation(self):
        for key,value in [('eigenpair_residual',1e-10),('normal_Z_min',0),('eigenvalue',1.)]:
            row=self.row(4.2);row['linear'][key]=value
            with self.assertRaises(ValueError):r.classify(row,self.trace(4.2),'',4.2)
        row=self.row(4.2);row['arguments_after']['minGap']=.5
        with self.assertRaises(ValueError):r.classify(row,self.trace(4.2),'',4.2)
    def test_duplicate_native_termination_is_refused(self):
        with self.assertRaises(ValueError):r.classify(self.row(4.2),self.trace(4.2)+'\n'+self.trace(4.2),'',4.2)
    def test_complete_point_reserve_boundary(self):
        run.admit_batch(400)
        with self.assertRaises(TimeoutError):run.admit_batch(400.000001)
    def test_stale_proof_refused_without_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'proof';p.write_text('{}')
            with self.assertRaises(ValueError):run.reference(dict(path=str(p),sha256='0'*64))
            self.assertEqual(p.read_text(),'{}')
    def test_primary_unreviewed_and_unresolved_refused(self):
        with self.assertRaises(ValueError):run.primary_gate(dict(schema='TiN-native-v2-independent-preflight-v1',status='pending',native_sources={}),Path('/unused'),{},None)
    def test_primary_unresolved_control_refuses_even_with_successful_process(self):
        expected=json.loads((run.ROOT.parent/'tin-screen-v1/SOURCES.json').read_text())
        gate=dict(schema='TiN-native-v2-independent-preflight-v1',status='review_passed',native_sources={},primary_process=dict(path='/primary/PROCESS.json',sha256='x'),primary_review=dict(path='/review',sha256='y'))
        process=dict(accepted=True,sources=expected,phase='TiN-fixed-screen',returncode=0,cleanup='group_absent')
        reader=SimpleNamespace(material=lambda unused:dict(cases=[dict(qualified_control_bracket_K=None)]))
        with patch.object(run,'reference',side_effect=[process,{}]):
            with self.assertRaisesRegex(ValueError,'unresolved'):run.primary_gate(gate,Path('/primary'),{},reader)
    def test_saved_bundle_full_join_and_corrupt_array_context_linear_rejections(self):
        def toml(data):
            lines=[]
            for key,value in data.items():
                if not isinstance(value,dict):
                    text='nan' if isinstance(value,float) and math.isnan(value) else json.dumps(value)
                    lines.append(key+' = '+text)
            for key,value in data.items():
                if isinstance(value,dict):lines.extend(['['+key+']',toml(value)])
            return '\n'.join(lines)+'\n'
        root=Path(r.__file__).parent;raw=root.parent/'public-panel-audit-v1/nbn-followup-v1/TiN-prim-a2f-phdos.dat'
        rows=[list(map(float,line.split()[:2])) for line in raw.read_text().splitlines()[2:] if line.strip()]
        xr=[v[0]*4.13566553853599 for v in rows];yr=[v[1] for v in rows]
        x=[xr[0]+(xr[-1]-xr[0])*i/199 for i in range(200)];y=[]
        for t in x:
            j=max(0,min(len(xr)-2,bisect_right(xr,t)-1));y.append(yr[j]+(yr[j+1]-yr[j])*(t-xr[j])/(xr[j+1]-xr[j]))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder).resolve();xb=struct.pack('=200d',*x);yb=struct.pack('=200d',*y)
            (path/'omega.bin').write_bytes(xb);(path/'spectrum.bin').write_bytes(yb)
            row=self.row(4.2);row.update(pid=123,cutoff_meV=10*xr[-1],omega_sha256=hashlib.sha256(xb).hexdigest(),spectrum_sha256=hashlib.sha256(yb).hexdigest())
            sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            row['runtime']=dict(pid=123,entrypoint=str(root/'driver.jl'),julia='1.10.10',threads=1,blas_threads=1,driver_sha256=sha(root/'driver.jl'),panel_sha256=sha(root.parent/'public-panel-audit-v1/panel.jl'),module_sha256=sha(root.parent/'current-scalar-v1/vendor/IsoME/src/IsoME.jl'),material='TiN-native-fixed')
            for key in ('arguments_before','arguments_after'):
                row[key].update(omega_c=row['cutoff_meV'],muc_AD=.1,muc_ME=row['mu_ME'],a2f_file=str(raw),a2f_unit='THz',outdir=str(path),mixing_beta=math.nan,a2f_Nef=math.nan)
            n=math.ceil((row['cutoff_meV']/(math.pi*.08617333262*4.2)-1)/2)+1
            row['linear'].update(n=n,last_frequency_meV=(2*n-1)*math.pi*.08617333262*4.2)
            (path/'POINT.toml').write_text(toml(row));(path/'LINEAR.toml').write_text(toml(row['linear']));(path/'trace.log').write_text(self.trace(4.2));(path/'warnings.log').write_text('')
            self.assertEqual(r.point(path,4.2)['side'],'cold')
            (path/'omega.bin').write_bytes(b'wrong')
            with self.assertRaises(ValueError):r.point(path,4.2)
            (path/'omega.bin').write_bytes(xb);(path/'LINEAR.toml').write_text('n = 1')
            with self.assertRaises(ValueError):r.point(path,4.2)
            (path/'LINEAR.toml').write_text(toml(row['linear']));row['arguments_before']['outdir']='/foreign';(path/'POINT.toml').write_text(toml(row))
            with self.assertRaises(ValueError):r.point(path,4.2)
    def test_original_v1_source_pins_remain_unchanged(self):
        old=Path(__file__).parent.parent/'tin-native-screen-v1/SOURCES.json'
        self.assertTrue(all(run.sha(p)==h for p,h in json.loads(old.read_text()).items()))
    def test_console_smoke_is_no_solve_both_headings_and_shared_initializer(self):
        text=Path(__file__).with_name('smoke.jl').read_text()
        self.assertIn('@test_throws ArgumentError',text);self.assertIn('for t in (4.2,10.)',text)
        self.assertIn('console=native_console(inp,log)',text)
        for call in ('IsoME.solve_eliashberg(','IsoME.calcLambda(','at_temperature('):self.assertNotIn(call,text)
    def test_accepted_synthetic_smoke_without_real_marker_refused(self):
        process=dict(accepted=True,phase='TiN-native-v2-console-smoke',returncode=0,cleanup='group_absent',sources={})
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):run.smoke_gate(process,Path(folder),Path('/julia'),{})
    def test_native_source_is_direct_not_cached_or_parser(self):
        text=Path(__file__).with_name('driver.jl').read_text()
        self.assertIn('IsoME.solve_eliashberg(t,inp,console,matval,log)',text)
        self.assertNotIn('solve_eliashberg_cached(',text)
        self.assertNotIn('IsoME.InputParser!',text)
        self.assertIn('IsoME.calc_AD_Tc(x,y,muad)',text)
        self.assertIn('isequal(before,args_dict(inp))',text)
        self.assertIn('console=native_console(inp,log)',text)
        helper=Path(__file__).with_name('console.jl').read_text()
        self.assertLess(helper.index('initOutputTable'),helper.index('formatTableHeader'))
        self.assertLess(helper.index('formatTableHeader'),helper.index('printStartMessage'))
        old=Path(__file__).parent.parent/'tin-native-screen-v1/driver.jl'
        self.assertNotIn('native_console(inp,log)',old.read_text())
if __name__=='__main__':unittest.main()
