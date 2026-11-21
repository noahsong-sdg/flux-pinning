"""Offline preparation and saved-output comparison regression checks."""
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PairTests(unittest.TestCase):
    def test_scalar_comparison(self):
        compare = load('compare')
        self.assertTrue(compare.same_scalar(float('nan'), float('nan')))
        self.assertTrue(compare.same_scalar(1., 1.))
        self.assertFalse(compare.same_scalar(0., -0.))
        self.assertFalse(compare.same_scalar(1., 1.0000000000000002))

    def test_preparation_preserves_original(self):
        run = load('run')
        with tempfile.TemporaryDirectory() as directory:
            study = Path(directory)/'study'
            run.prepare(study)
            manifest = run.json.loads((run.REFERENCE/'INPUTS.json').read_text())
            for name in manifest['files']:
                expected = (run.REFERENCE/name).read_bytes()
                if name == 'run_reference.py':
                    expected = expected.replace(b'2400', b'1200')
                    expected = expected.replace(b"output, dest / 'stderr.txt')", b"output.parent, dest / 'stderr.txt')")
                    expected = expected.replace(b'supervisor.check_limits(start + 1200, output)', b'supervisor.check_limits(start + 1200, output.parent)')
                self.assertEqual((study/'original'/name).read_bytes(), expected)
            variant = run.json.loads((study/'cached/INPUTS.json').read_text())
            self.assertEqual(set(variant['files'])-set(manifest['files']),
                             {'variant/load_solver.jl','variant/cached_kernel.jl'})
            changed = [name for name in manifest['files'] if (study/'cached'/name).read_bytes() != (run.REFERENCE/name).read_bytes()]
            self.assertEqual(set(changed), {'entry.jl', 'run_reference.py'})
            for name, item in variant['files'].items():
                self.assertEqual(run.digest(study/'cached'/name), item['sha256'])
            self.assertIn('solver=IsoME.solve_eliashberg_cached', (study/'cached/entry.jl').read_text())

    def test_inprocess_cancellation_cleans_owned_workers(self):
        run = load('run')
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run.prepare(base/'study')
            fake = base/'fake-julia'
            pidfile = base/'worker.pid'
            fake.write_text('#!' + sys.executable + '\nimport os,time\nfrom pathlib import Path\nPath(' + repr(str(pidfile)) + ').write_text(str(os.getpid()))\ntime.sleep(30)\n')
            fake.chmod(0o755)
            code = ("import importlib.util; from pathlib import Path; from types import SimpleNamespace; "
                    + "s=importlib.util.spec_from_file_location('pair'," + repr(str(ROOT/'run.py')) + "); "
                    + "m=importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                    + "m.run_arm(Path(" + repr(str(base/'study/original')) + "),"
                    + "SimpleNamespace(julia=" + repr(str(fake)) + ",depot=" + repr(str(base)) + "),"
                    + "Path(" + repr(str(base/'original')) + "))")
            with (base/'controller.log').open('w') as stream:
                child = subprocess.Popen([sys.executable,'-c',code],stdout=stream,stderr=stream)
                try:
                    for _ in range(150):
                        if pidfile.exists():
                            break
                        if child.poll() is not None:
                            self.fail((base/'controller.log').read_text())
                        time.sleep(.02)
                    self.assertTrue(pidfile.exists())
                    worker = int(pidfile.read_text())
                    child.send_signal(signal.SIGTERM)
                    self.assertNotEqual(child.wait(timeout=5),0)
                    state = subprocess.run(['/bin/ps','-o','stat=','-p',str(worker)],capture_output=True,text=True,check=False)
                    self.assertTrue(not state.stdout.strip() or state.stdout.strip().startswith('Z'))
                    receipt = json.loads((base/'original/RESULT.json').read_text())
                    self.assertEqual(receipt['status'],'failed')
                    self.assertIn('Cancelled by signal',receipt['failure'])
                finally:
                    if child.poll() is None:
                        child.kill()
                        child.wait()

    def saved_pair(self, directory):
        # Synthetic fixture runtime/commands around retained real scalar output.
        # These temporary records are never reported as a new material run.
        run, compare = load('run'), load('compare')
        output = Path(directory)
        run.prepare(output/'study')
        for path in ('original','cached'):
            run.shutil.copytree(run.REFERENCE/'sample-run-001',output/path)
            package = output/'study'/path
            receipt_path = output/path/'RESULT.json'
            receipt = json.loads(receipt_path.read_text())
            receipt['input_manifest_sha256'] = run.digest(package/'INPUTS.json')
            receipt['runner_sha256'] = run.digest(package/'run_reference.py')
            for index,point in enumerate(receipt['points']):
                dest = output/path/f'point-{index:02d}'
                point['receipt']['command'] = ['fixture-julia','--startup-file=no','--history-file=no',
                    '--project='+str(package/'env'),str(package/'entry.jl'),str(point['temperature_K']),
                    str(dest),str(package/'inputs/nb-a2f-mev.dat')]
                for filename in ('parsed.toml','raw.toml'):
                    actual = dest/filename
                    import re
                    text = actual.read_text()
                    text = re.sub(r'^a2f_file = .*$', 'a2f_file = '+json.dumps(str(package/'inputs/nb-a2f-mev.dat')),text,flags=re.MULTILINE)
                    text = re.sub(r'^outdir = .*$', 'outdir = '+json.dumps(str(dest)),text,flags=re.MULTILINE)
                    actual.write_text(text)
                module = package/'vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl'
                runtime = '\nisome_path = ' + json.dumps(str(module)) + '\n'
                # Replace the existing path; other runtime fields remain fixture values.
                import re
                text = (dest/'runtime.toml').read_text()
                text = re.sub(r'^isome_path = .*$',runtime.strip(),text,flags=re.MULTILINE)
                if path == 'cached':
                    body = compare.expected_generated(package)
                    (dest/'generated_solver.jl').write_bytes(body)
                    text += '\nalgorithm_variant = "exact-scalar-reuse-v1"\n'
                    for key,name in [('cache_sha256','cached_kernel.jl'),('loader_sha256','load_solver.jl')]:
                        text += key+' = "'+run.digest(package/'variant'/name)+'"\n'
                    text += 'generated_solver_sha256 = "'+run.hashlib.sha256(body).hexdigest()+'"\n'
                (dest/'runtime.toml').write_text(text)
            receipt_path.write_text(json.dumps(receipt))
        return compare, output

    def test_saved_pair_and_corrupt_scalar_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            compare, output = self.saved_pair(directory)
            self.assertTrue(compare.compare(output)['accepted'])
            raw = output/'cached/point-00/raw.toml'
            text = raw.read_text()
            raw.write_text(text.replace('z = ', 'z = 1 # ',1))
            with self.assertRaises(ValueError):
                compare.compare(output)

    def test_stale_variant_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            compare, output = self.saved_pair(directory)
            runtime = output/'cached/point-00/runtime.toml'
            runtime.write_text(runtime.read_text().replace('exact-scalar-reuse-v1','stale-candidate'))
            with self.assertRaisesRegex(ValueError,'Cached runtime'):
                compare.compare(output)

    def test_wrong_input_path_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            compare, output = self.saved_pair(directory)
            receipt = output/'cached/RESULT.json'
            data = json.loads(receipt.read_text())
            data['points'][0]['receipt']['command'][7] = '/other/input.dat'
            receipt.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'package binding'):
                compare.compare(output)

    def test_wrong_actual_input_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            compare, output = self.saved_pair(directory)
            for filename in ('parsed.toml','raw.toml'):
                file = output/'cached/point-00'/filename
                file.write_text(file.read_text().replace('inputs/nb-a2f-mev.dat','inputs/other.dat'))
            with self.assertRaisesRegex(ValueError,'input-path binding'):
                compare.compare(output)

    def test_iteration_trajectory_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            compare, output = self.saved_pair(directory)
            trace = output/'cached/point-00/trace.log'
            trace.write_text(trace.read_text().replace('|   0    |     1.00', '|   0    |     1.01',1))
            with self.assertRaisesRegex(ValueError,'trajectory'):
                compare.compare(output)


if __name__ == '__main__':
    unittest.main()
