"""Process-control tests use harmless Python workers, not Julia calculations."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest

ROOT=Path(__file__).resolve().parent


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.session=load(ROOT/'session.py','session_test')
        self.reference=load(ROOT.parent/'isome-reference/run_reference.py','reference_test')
        self.supervisor=load(ROOT.parent/'portable-kernel/run.py','supervisor_test')
        self.supervisor.time=SimpleNamespace(monotonic=self.reference.clock,sleep=time.sleep)

    def test_stale_completion_rejects(self):
        request={'sequence':1,'temperature_K':10.,'destination':'/fixture/point-00'}
        good={**request,'worker_pid':123,'request_sha256':'abc'}
        self.session.check_completion(good,request,123,'abc')
        for key,value in [('sequence',2),('temperature_K',16.),('destination','/old/point'),
                          ('worker_pid',456),('request_sha256','wrong')]:
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'identity'):
                self.session.check_completion({**good,key:value},request,123,'abc')

    def test_expired_marker_is_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            marker=root/'complete.toml'
            marker.write_text('sequence = 1\n')
            with self.assertRaises(TimeoutError):
                self.session.wait_for(None,marker,self.reference.clock()-1,root,self.supervisor)

    def test_shared_output_bytes_prevent_wait(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            with (root/'other-arm.bin').open('wb') as stream: stream.truncate(64*1024**2)
            with self.assertRaisesRegex(RuntimeError,'disk threshold'):
                self.session.wait_for(None,root/'missing',self.reference.clock()+1,root,self.supervisor)

    def test_timeout_cleans_direct_worker(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'],start_new_session=True)
            try:
                with self.assertRaises(TimeoutError):
                    self.session.wait_for(child,root/'missing',self.reference.clock()+.08,root,self.supervisor)
            finally:
                self.supervisor.stop_owned(child)
            self.assertIsNotNone(child.returncode)

    def test_early_exit_rejects(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            child=subprocess.Popen([sys.executable,'-c','pass'],start_new_session=True)
            try:
                with self.assertRaisesRegex(RuntimeError,'before completion'):
                    self.session.wait_for(child,root/'missing',self.reference.clock()+2,root,self.supervisor)
            finally: self.supervisor.stop_owned(child)

    def test_cancel_preserves_failed_receipts_and_stops_worker(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory)
            fake=base/'fake-julia'
            fake.write_text('#!'+sys.executable+'\nimport os,sys,time\nfrom pathlib import Path\nout=Path(sys.argv[-1])\n(out/"ready.toml").write_text("worker_pid = "+str(os.getpid())+"\\nsequence = 0\\nexecution_kind = \\\"fixture\\\"\\n")\n(out/"worker.pid").write_text(str(os.getpid()))\nsys.stdin.readline()\ntime.sleep(30)\n')
            fake.chmod(0o755)
            output=base/'result'
            with (base/'controller.log').open('w') as stream:
                child=subprocess.Popen([sys.executable,str(ROOT/'run.py'),'--phase','qualify',
                    '--julia',str(fake),'--depot',str(base),'--output',str(output)],stdout=stream,stderr=stream)
                try:
                    for _ in range(150):
                        if (output/'fixture/point-00/request.toml').exists(): break
                        if child.poll() is not None: self.fail((base/'controller.log').read_text())
                        time.sleep(.02)
                    self.assertTrue((output/'fixture/point-00/request.toml').exists())
                    worker=int((output/'fixture/worker.pid').read_text())
                    child.send_signal(signal.SIGTERM)
                    self.assertNotEqual(child.wait(timeout=5),0)
                    state=subprocess.run(['/bin/ps','-o','stat=','-p',str(worker)],capture_output=True,text=True,check=False)
                    self.assertTrue(not state.stdout.strip() or state.stdout.strip().startswith('Z'))
                    for receipt in (output/'RESULT.json',output/'fixture/RESULT.json'):
                        data=json.loads(receipt.read_text())
                        self.assertEqual(data['status'],'failed')
                        self.assertIn('Cancelled by signal',data['failure'])
                finally:
                    if child.poll() is None: child.kill();child.wait()


if __name__=='__main__': unittest.main()
