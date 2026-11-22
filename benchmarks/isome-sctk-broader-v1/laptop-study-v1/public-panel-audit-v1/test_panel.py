"""Small saved-data/owned-worker checks. No Julia or material solver."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import run
import saved_reader as r


class Tests(unittest.TestCase):
    def test_frozen_indifference_and_control_failures(self):
        self.assertEqual(r.label([4.46,4.5],4.2),'escalate')
        self.assertEqual(r.label([3.8,3.9],4.2),'exclude')
        self.assertEqual(r.label([4.2,4.3],4.2),'boundary')
        self.assertEqual(r.label(None,4.2),'unresolved')
        self.assertIsNone(r.reference([[1,1.04],None,[1,1.04]]))
        self.assertIsNone(r.reference([[1,1.04],[1.3,1.34],[1,1.04]]))
        self.assertEqual(r.reference([[1,1.04],[1.01,1.05],[.99,1.03]]),[.99,1.05])

    def test_raw_hashes_and_math_copy(self):
        manifest=json.loads((r.ROOT/'MANIFEST.json').read_text())
        self.assertEqual(len(manifest['files']),4)
        for row in manifest['files']:
            path=r.ROOT/row['path'];self.assertEqual(r.sha(path),row['sha256']);self.assertEqual(path.stat().st_size,row['bytes'])
        study=(r.ROOT.parent/'reliability-v1/study.jl').read_text();panel=(r.ROOT/'panel.jl').read_text()
        exact=study[study.index('function stability('):study.index('function qualify(')]
        self.assertIn(exact,panel)

    def test_stale_source_refused(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);file=root/'saved_reader.py';file.write_text((r.ROOT/'saved_reader.py').read_text())
            (root/'SOURCES.json').write_text(json.dumps({str(file):'0'*64}))
            with patch.object(run,'ROOT',root):
                with self.assertRaises(ValueError):run.verify()

    def test_missing_stale_qualification_refused(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);(root/'PROCESS.json').write_text(json.dumps({'accepted':False}))
            with self.assertRaises(ValueError):run.qualification(root)

    def test_foreign_panel_qualification_pid_or_command_refused(self):
        with tempfile.TemporaryDirectory() as name:
            output=Path(name);(output/'panel').mkdir();args=SimpleNamespace(panel_qualification=output,julia=Path(sys.executable),material='Al')
            prior=dict(accepted=True,sources={},phase='qualify',returncode=0,cleanup='group_absent',pid=5,command=['foreign'])
            (output/'PROCESS.json').write_text(json.dumps(prior));(output/'panel/RUNTIME.toml').write_text('pid = 5\n')
            with self.assertRaises(ValueError):run.panel_qualification(args,{},None)
            prior['command']=run.command_for(args,'qualify',output);prior['pid']=6
            (output/'PROCESS.json').write_text(json.dumps(prior))
            with self.assertRaises(ValueError):run.panel_qualification(args,{},None)

    def worker(self,code,cancel=False):
        with tempfile.TemporaryDirectory() as name:
            output=Path(name);receipt={};observer=SimpleNamespace(clock=time.monotonic,sample_descendants=lambda stop,obs:stop.wait())
            owned=run.load('public_test_owned',r.ROOT.parent/'portable-kernel/run.py')
            timer=threading.Timer(.15,lambda:os.kill(os.getpid(),signal.SIGTERM)) if cancel else None
            try:
                if timer:timer.start()
                run.execute([sys.executable,'-E','-B','-S','-c',code],output,os.environ.copy(),observer,owned,receipt,30)
            finally:
                if timer:timer.cancel()
            return receipt

    def test_real_tiny_worker_exit_cleanup(self):
        receipt=self.worker("print('tiny fixture')")
        self.assertEqual(receipt['returncode'],0);self.assertTrue(receipt['cleanup'])

    def test_cancel_stops_owned_worker(self):
        with self.assertRaises(KeyboardInterrupt):self.worker('import time;time.sleep(10)',True)

    def test_failed_worker_is_not_success(self):
        with self.assertRaises(subprocess.CalledProcessError):self.worker('raise SystemExit(3)')


if __name__=='__main__':unittest.main()
