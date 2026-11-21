"""Regression: combined output usage must prevent a new owned worker launch."""
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parent


class CombinedOutputTests(unittest.TestCase):
    def test_other_arm_bytes_prevent_launch(self):
        spec = importlib.util.spec_from_file_location('pair_for_disk_test', ROOT/'run.py')
        pair = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pair)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pair.prepare(root/'study')
            # Sparse bytes exercise logical file-size accounting without allocating 64 MiB.
            with (root/'other-arm-output.bin').open('wb') as stream:
                stream.truncate(64*1024**2)
            marker = root/'worker-started'
            fake = root/'fake-julia'
            fake.write_text('#!/bin/sh\ntouch "'+str(marker)+'"\n')
            fake.chmod(0o755)
            args = SimpleNamespace(julia=str(fake),depot=str(root))
            with self.assertRaisesRegex(RuntimeError,'Output disk threshold'):
                pair.run_arm(root/'study/original',args,root/'original')
            self.assertFalse(marker.exists())
            result = json.loads((root/'original/RESULT.json').read_text())
            self.assertEqual(result['status'],'failed')
            self.assertIn('Output disk threshold',result['failure'])


if __name__ == '__main__':
    unittest.main()
