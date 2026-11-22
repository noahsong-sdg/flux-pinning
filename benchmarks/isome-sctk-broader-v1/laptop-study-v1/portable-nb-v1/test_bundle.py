import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bundle', HERE / 'bundle.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
MANIFEST = json.loads((HERE / 'FILES.json').read_text())


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.destination = self.root / 'external'

    def build(self):
        return b.build(HERE.parent, self.destination, MANIFEST)

    def test_exact_copy_and_clean_contract(self):
        result = self.build()
        self.assertEqual(result['files'], 40)
        self.assertLess(result['payload_bytes'], b.LIMIT)
        for name, row in MANIFEST['files'].items():
            self.assertEqual(b.digest((self.destination / name).read_bytes()), row['sha256'])
        command = [sys.executable, '-E', '-B', '-S', str(self.destination / 'decision-contract-v1/tc.py'), 'validate']
        p = subprocess.run(command, cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertEqual(json.loads(p.stdout)['status'], 'qualified-input')
        self.assertEqual(b.verify(self.destination, MANIFEST)['status'], 'bundle-verified')

    def test_exclusive_destination(self):
        self.destination.mkdir()
        with self.assertRaises(FileExistsError): self.build()
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_stale_or_pre_migration_manifest(self):
        for schema in (None, 'old-bundle-v0'):
            m = dict(MANIFEST, schema=schema)
            with self.assertRaises(ValueError): b.build(HERE.parent, self.destination, m)
        self.assertFalse(self.destination.exists())

    def test_missing_transitive_helper(self):
        m = json.loads(json.dumps(MANIFEST))
        del m['files']['portable-kernel/run.py']
        with self.assertRaises(ValueError): b.build(HERE.parent, self.destination, m)
        self.assertFalse(self.destination.exists())

    def test_stale_file_and_extra_file(self):
        self.build()
        p = self.destination / 'current-scalar-v1/cached_kernel.jl'
        p.write_bytes(p.read_bytes() + b'\n')
        with self.assertRaises(ValueError): b.verify(self.destination, MANIFEST)
        p.write_bytes((HERE.parent / p.relative_to(self.destination)).read_bytes())
        (self.destination / 'unexpected').write_text('x')
        with self.assertRaises(ValueError): b.verify(self.destination, MANIFEST)

    def test_symlink_and_path_escape(self):
        self.build()
        p = self.destination / 'current-scalar-v1/driver.jl'
        p.unlink()
        p.symlink_to(HERE.parent / 'current-scalar-v1/driver.jl')
        with self.assertRaises(ValueError): b.verify(self.destination, MANIFEST)
        for name in ('../escape', '/absolute', 'a/../b', './bad'):
            with self.assertRaises(ValueError): b.relative(name)

    def test_no_original_checkout_execution_literals(self):
        for name in MANIFEST['files']:
            if name.endswith(('.py', '.jl', '.toml')):
                body = (HERE.parent / name).read_text()
                self.assertNotIn(str(HERE.parent), body, name)
        env = (HERE.parent / 'current-scalar-v1/env/Manifest.toml').read_text()
        self.assertIn('path = "../vendor/IsoME"', env)


if __name__ == '__main__': unittest.main()
