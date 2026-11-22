import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('supervise', HERE / 'supervise.py')
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
o = s.load('observer_fixture', HERE.parent / 'isome-reference/run_reference.py')
c = s.load('cleanup_fixture', HERE.parent / 'portable-kernel/run.py')


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def run_child(self, script, preflight=lambda: None, seconds=8, reserve=6):
        return s.execute([sys.executable, '-E', '-B', '-S', '-c', script],
                         self.root, self.root / 'control', seconds, o, c,
                         preflight, reserve=reserve, grace=1)

    def test_success_and_no_bytecode_env(self):
        r = self.run_child('import os; assert os.environ["PYTHONDONTWRITEBYTECODE"]=="1"')
        self.assertTrue(r['accepted'])
        self.assertTrue(r['cleanup_verified'])
        self.assertEqual(json.loads((self.root / 'control/HOST.json').read_text()), r)

    def test_failed_command_preserved(self):
        r = self.run_child('raise SystemExit(7)')
        self.assertFalse(r['accepted'])
        self.assertEqual(r['returncode'], 7)
        self.assertTrue(r['cleanup_verified'])

    def test_stale_preflight_never_launches(self):
        def stale(): raise ValueError('stale pins')
        r = self.run_child('raise AssertionError("must not launch")', stale)
        self.assertFalse(r['accepted'])
        self.assertNotIn('pid', r)
        self.assertIn('stale pins', r['failure'])

    def test_nested_tc_handler_detached_descendant(self):
        grandchild = self.root / 'grandchild.py'
        grandchild.write_text('import signal,time\nfrom pathlib import Path\n'
            + f'signal.signal(signal.SIGTERM, lambda s,f: (Path({str(self.root / "stopped")!r}).write_text("yes"),exit(0)))\n'
            + 'while True: time.sleep(.02)\n')
        controller = self.root / 'controller.py'
        controller.write_text('import signal,subprocess,sys,time\n'
            + f'p=subprocess.Popen([sys.executable,"-B",{str(grandchild)!r}],start_new_session=True)\n'
            + 'def stop(s,f):\n p.send_signal(s); p.wait(timeout=1); raise SystemExit(0)\n'
            + 'signal.signal(signal.SIGTERM,stop)\nwhile True: time.sleep(.02)\n')
        tc = HERE.parent / 'decision-contract-v1/tc.py'
        script = ('import importlib.util,sys; '
                  + f's=importlib.util.spec_from_file_location("actual_tc",{str(tc)!r}); '
                  + 'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); '
                  + f'm.run_controller([sys.executable,"-B",{str(controller)!r}])')
        r = self.run_child(script)
        self.assertFalse(r['accepted'])
        self.assertIn('cleanup boundary', r['failure'])
        self.assertTrue(r['cleanup_verified'])
        self.assertTrue((self.root / 'stopped').exists())
        self.assertLess(r['elapsed_seconds'], 8)

    def test_aggregate_output_refuses_before_launch(self):
        with (self.root / 'large').open('wb') as f: f.truncate(64 * 1024**2)
        r = self.run_child('raise AssertionError("must not launch")')
        self.assertFalse(r['accepted'])
        self.assertNotIn('pid', r)
        self.assertIn('Aggregate output', r['failure'])


if __name__ == '__main__': unittest.main()
