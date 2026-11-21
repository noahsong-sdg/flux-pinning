import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import run_install as install


class InstallationContract(unittest.TestCase):
    def test_no_host_depot_or_load_path(self):
        with patch.dict(os.environ, {'JULIA_DEPOT_PATH': '/old', 'JULIA_LOAD_PATH': '/old'}):
            env = install.environment(Path('/new'))
        self.assertEqual(env['JULIA_DEPOT_PATH'], '/new')
        self.assertEqual(env['JULIA_LOAD_PATH'], '@:@stdlib')
        self.assertEqual(env['JULIA_PKG_PRECOMPILE_AUTO'], '0')

    def test_deadline_disk_and_reserve(self):
        reference = SimpleNamespace(clock=lambda: 3)
        supervisor = SimpleNamespace(disk_bytes=lambda _: 0)
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(install.shutil, 'disk_usage', return_value=SimpleNamespace(free=install.FREE_BYTES)):
                install.check_limits(reference, supervisor, 4, Path(directory))
                with self.assertRaises(TimeoutError):
                    install.check_limits(reference, supervisor, 3, Path(directory))
                supervisor.disk_bytes = lambda _: install.DISK_BYTES
                with self.assertRaises(RuntimeError):
                    install.check_limits(reference, supervisor, 4, Path(directory))
            supervisor.disk_bytes = lambda _: 0
            with patch.object(install.shutil, 'disk_usage', return_value=SimpleNamespace(free=0)):
                with self.assertRaises(RuntimeError):
                    install.check_limits(reference, supervisor, 4, Path(directory))

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            old = output / 'RESULT.json'
            old.write_text('old evidence')
            with self.assertRaises(FileExistsError):
                install.run(Path('/unused'), output)
            self.assertEqual(old.read_text(), 'old evidence')


if __name__ == '__main__':
    unittest.main()
