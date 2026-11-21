"""Negative checks against retained v2 qualification, without invoking Julia."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import read_results as reader


class SavedQualification(unittest.TestCase):
    def fixture(self,root):
        target=Path(root)/'saved'
        shutil.copytree(reader.ROOT/'qualification-001/qualify',target)
        return target

    def test_original_saved_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(reader.qualification(self.fixture(directory))['accepted'])

    def test_changed_generated_solver(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=self.fixture(directory)
            path=folder/'GENERATED_SOLVER.jl'
            path.write_text(path.read_text().replace('inp.conv_thr','1e-3',1))
            with self.assertRaisesRegex(ValueError,'Generated solver edits'):
                reader.qualification(folder)

    def test_stale_process_and_startup(self):
        for field,value in [('pid',-1),('returncode',1),('accepted',False),('command',[])]:
            with self.subTest(field=field),tempfile.TemporaryDirectory() as directory:
                folder=self.fixture(directory);path=folder/'PROCESS.json'
                data=json.loads(path.read_text());data[field]=value
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):reader.qualification(folder)

    def test_old_runtime_source(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=self.fixture(directory);path=folder/'RUNTIME.toml'
            text=path.read_text();digest=reader.sha(reader.ROOT/'vendor/IsoME/src/IsoME.jl')
            self.assertIn(digest,text)
            path.write_text(text.replace(digest,'0'*64))
            with self.assertRaisesRegex(ValueError,'Module source'):reader.qualification(folder)


if __name__=='__main__':unittest.main()
