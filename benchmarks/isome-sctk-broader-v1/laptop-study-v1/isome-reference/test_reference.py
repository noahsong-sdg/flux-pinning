import json
from pathlib import Path
import shutil
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import run_reference as execution
import read_results as independent

ROOT = Path(__file__).resolve().parent
# Tests use bundled small historical point files, not a material solver.


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'point'
        shutil.copytree(ROOT / 'test-fixtures/cold', self.path)
        self.reference = json.loads((ROOT / 'EXPECTED_PARAMETERS.json').read_text())

    def test_saved_cold_point(self):
        self.assertEqual(execution.inspect_point(self.path, 4.)['status'], 'cold')
        self.assertEqual(independent.audit_point(self.path, 4., self.reference)[0], 'cold')

    def test_saved_hot_threshold_point(self):
        shutil.rmtree(self.path)
        shutil.copytree(ROOT / 'test-fixtures/hot', self.path)
        self.assertEqual(execution.inspect_point(self.path, 16.)['status'], 'hot')
        self.assertEqual(independent.audit_point(self.path, 16., self.reference)[0], 'hot')

    def test_exhausted_solver_rejects(self):
        p = self.path / 'trace.log'
        p.write_text(p.read_text().replace('Convergence achieved for T =', 'Convergence not achieved within'))
        for reader in (lambda: execution.inspect_point(self.path, 4.),
                       lambda: independent.audit_point(self.path, 4., self.reference)):
            with self.assertRaises(ValueError):
                reader()

    def test_stale_parameter_and_wrong_temperature_reject(self):
        with self.assertRaises(ValueError):
            execution.inspect_point(self.path, 5.)
        p = self.path / 'parsed.toml'
        p.write_text(p.read_text().replace('omega_c = 9000.0', 'omega_c = 7000.0'))
        for reader in (lambda: execution.inspect_point(self.path, 4.),
                       lambda: independent.audit_point(self.path, 4., self.reference)):
            with self.assertRaises(ValueError):
                reader()

    def test_input_corruption_rejects(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / 'input').write_text('changed')
            (p / 'INPUTS.json').write_text(json.dumps({'files': {'input': {'sha256': '0' * 64}}}))
            with self.assertRaisesRegex(ValueError, 'Input/source changed'):
                execution.verify_inputs(p)

    def test_failed_result_is_not_a_bracket(self):
        (self.path / 'RESULT.json').write_text(json.dumps({'status': 'failed'}))
        with self.assertRaisesRegex(ValueError, 'Unaccepted run'):
            independent.inspect(self.path)

    def test_continuous_clock_advances(self):
        before = execution.clock()
        time.sleep(.01)
        self.assertGreater(execution.clock(), before)

    def test_sigterm_preserves_failed_receipt(self):
        executable = Path(self.temp.name) / 'fake-julia'
        executable.write_text('#!/bin/sh\nsleep 30\n')
        executable.chmod(0o755)
        output = Path(self.temp.name) / 'cancelled'
        with (Path(self.temp.name) / 'runner.log').open('w') as log:
            child = subprocess.Popen([sys.executable, str(ROOT / 'run_reference.py'),
                                      '--julia', str(executable), '--output', str(output)],
                                     stdout=log, stderr=log)
            try:
                for _ in range(100):
                    if (output / 'point-00/stderr.txt').exists():
                        break
                    time.sleep(.02)
                self.assertTrue((output / 'point-00/stderr.txt').exists())
                os.kill(child.pid, signal.SIGTERM)
                self.assertNotEqual(child.wait(timeout=5), 0)
            finally:
                if child.poll() is None:
                    child.kill(); child.wait()
        receipt = json.loads((output / 'RESULT.json').read_text())
        self.assertEqual(receipt['status'], 'failed')
        self.assertIn('Cancelled by signal', receipt['failure'])
        self.assertTrue((output / 'point-00/stderr.txt').exists())

    def test_invalid_runtime_rejects(self):
        p = self.path / 'runtime.toml'
        p.write_text(p.read_text().replace('julia_threads = 1', 'julia_threads = 4'))
        for reader in (lambda: execution.inspect_point(self.path, 4.),
                       lambda: independent.audit_point(self.path, 4., self.reference)):
            with self.assertRaises(ValueError):
                reader()


if __name__ == '__main__':
    unittest.main()
