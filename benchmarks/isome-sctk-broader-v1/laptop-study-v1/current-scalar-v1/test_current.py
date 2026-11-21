"""Offline protocol checks. Synthetic reader fixtures are not material results."""
import copy
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import read_results as reader
import run


def parameters():
    return dict(mu=.3,typEl=10000.,omega_c=9000.,minGap=.01,conv_thr=1e-5,
        N_it=100000,min_it=15,nItFullCoul=10,sparseSamplingTemp=2.,cDOS_flag=1,
        include_Weep=0,mu_flag=1,unscaled_spectrum=True,native_mixing=True,
        spectrum_points=100,input_sha256='c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3',
        mixing_schedule=[max(.6,1.-.05*(i-1)) for i in range(1,17)],
        **{key:1. for key in ('lambda','BCS_gap_meV','muc_ME','muc_AD','phonon_reference_meV')})


class CurrentProtocol(unittest.TestCase):
    def test_v1_context_cannot_be_accepted_as_v2(self):
        data=parameters()
        self.assertEqual(reader.parameters(data),data)
        for key,value in [('spectrum_points',1000),('mixing_schedule',[.5]*16),
                          ('min_it',10),('unscaled_spectrum',False),('conv_thr',1e-4)]:
            stale=copy.deepcopy(data);stale[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError): reader.parameters(stale)

    def test_nonfinite_parser_output_is_rejected(self):
        data=parameters();data['lambda']=float('nan')
        with self.assertRaises(ValueError): reader.parameters(data)

    def test_exact_three_edit_loader_boundaries(self):
        root=reader.ROOT
        source=(root/'vendor/IsoME/src/TcSearch.jl').read_text()
        body='\n'.join(source.split('\n')[22:355])+'\n'
        self.assertTrue(body.startswith('function solve_eliashberg('))
        self.assertTrue(body.rstrip().endswith('end'))
        self.assertEqual(body.count('    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)'),1)
        self.assertEqual(body.count('new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, deltaip, muc_ME, wgCoulomb)'),1)
        self.assertIn(hashlib.sha256(source.encode()).hexdigest(),(root/'load_solver.jl').read_text())
        self.assertEqual((root/'cached_kernel.jl').read_bytes(),(root.parent/'exact-reuse-v1/cached_kernel.jl').read_bytes())

    def test_deadline_disk_and_free_reserve(self):
        reference=SimpleNamespace(clock=lambda:2.)
        supervisor=SimpleNamespace(disk_bytes=lambda _:0)
        with patch.object(run.shutil,'disk_usage',return_value=SimpleNamespace(free=2*1024**3)):
            run.limits(reference,supervisor,3.,Path('.'))
            with self.assertRaises(TimeoutError):run.limits(reference,supervisor,2.,Path('.'))
            supervisor.disk_bytes=lambda _:64*1024**2
            with self.assertRaises(RuntimeError):run.limits(reference,supervisor,3.,Path('.'))
        supervisor.disk_bytes=lambda _:0
        with patch.object(run.shutil,'disk_usage',return_value=SimpleNamespace(free=0)):
            with self.assertRaises(RuntimeError):run.limits(reference,supervisor,3.,Path('.'))

    def test_nonfinite_failure_is_not_hot(self):
        expected=parameters();arguments=dict(mu=.3,unset=float('nan'))
        parsed=dict(parameters=expected,arguments_before=arguments)
        raw=dict(temperature_K=16.,sequence=2,cold=False,z=1.,gap_meV=float('nan'),
                 z_bits=str(struct.unpack('=Q',struct.pack('=d',1.))[0]),
                 gap_bits=str(struct.unpack('=Q',struct.pack('=d',float('nan')))[0]),
                 arguments_after=arguments)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);trace=path/'trace.log'
            marker='Temperature (T = 16.0 K) too high, gap value already smaller than 0.01 meV!'
            trace.write_text('| 0 | initial |\n| 16 | final |\n'+marker)
            with patch.object(reader,'toml',side_effect=lambda p: parsed if p.name=='parsed.toml' else raw):
                accepted=reader.point(path,16.,2,expected)
                self.assertFalse(accepted['cold'])
                for failure in ('Self energy became NaN','Convergence not achieved within','WARNING'):
                    trace.write_text('| 16 | final |\n'+marker+'\n'+failure)
                    with self.subTest(failure=failure),self.assertRaises(ValueError):
                        reader.point(path,16.,2,expected)

    def test_pinned_sources_and_stale_source_rejection(self):
        self.assertTrue(run.verify()[0])
        with patch.object(run,'load',return_value=SimpleNamespace(sha=lambda _:'wrong')):
            with self.assertRaises(ValueError):run.verify()

    def test_late_next_marker_cannot_reset_expired_point(self):
        with tempfile.TemporaryDirectory() as directory:
            shared=Path(directory);output=shared/'original'
            worker=shared/'fake-julia'
            worker.write_text('#!'+sys.executable+'\n'+
                'from pathlib import Path\nimport sys,time\n'+
                'o=Path(sys.argv[7])\n'+
                'for i in (1,2):\n'+
                ' p=o/("point-%02d"%(i-1));p.mkdir()\n'+
                ' (p/"started.toml").write_text("sequence = %d\\n"%i)\n'+
                ' x=sys.stdin.readline()\n'+
                ' if i==2:(o/"wrongly-admitted").write_text(x)\n'+
                'time.sleep(10)\n')
            worker.chmod(0o700)
            clock=lambda:421. if (output/'point-01/started.toml').exists() else 0.
            reference=SimpleNamespace(clock=clock,sample_descendants=lambda stop,obs:stop.wait())
            supervisor=run.load('tested_cleanup',run.ROOT.parent/'portable-kernel/run.py')
            args=SimpleNamespace(julia=worker,depot=shared,qualification=shared)
            with patch.object(run.shutil,'disk_usage',return_value=SimpleNamespace(free=2*1024**3)):
                with self.assertRaisesRegex(TimeoutError,'Point deadline'):
                    run.execute('original',output,args,shared,reference,supervisor)
            self.assertFalse((output/'wrongly-admitted').exists())
            self.assertFalse(json.loads((output/'PROCESS.json').read_text())['accepted'])


if __name__=='__main__':unittest.main()
