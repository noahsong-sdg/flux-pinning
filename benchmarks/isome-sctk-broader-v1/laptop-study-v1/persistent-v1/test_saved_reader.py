"""Mutate temporary copies of the real kernel-free reset fixture."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tarfile
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent


class SavedReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.output=Path(self.temp.name)/'saved'
        source=ROOT/'qualification-001'
        shutil.copytree(source,self.output,ignore=shutil.ignore_patterns('study'))
        metadata=json.loads((self.output/'ARCHIVE.json').read_text())
        archive=self.output/'study.tar.gz'
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),metadata['archive_sha256'])
        with tarfile.open(archive) as tar:tar.extractall(self.output,filter='data')
        spec=importlib.util.spec_from_file_location('persistent_reader_fixture',ROOT/'read_results.py')
        self.reader=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.reader)

    def tearDown(self):
        self.temp.cleanup()

    def change_receipt(self,key,value):
        path=self.output/'fixture/RESULT.json'
        data=json.loads(path.read_text());data[key]=value
        path.write_text(json.dumps(data))

    def test_relocated_fixture_accepts(self):
        self.assertTrue(self.reader.inspect_fixture(self.output)['accepted'])

    def test_wrong_manifest_rejects(self):
        self.change_receipt('input_manifest_sha256','0'*64)
        with self.assertRaisesRegex(ValueError,'manifest binding'):
            self.reader.inspect_fixture(self.output)

    def test_wrong_controller_rejects(self):
        self.change_receipt('controller_sha256','0'*64)
        with self.assertRaisesRegex(ValueError,'controller binding'):
            self.reader.inspect_fixture(self.output)

    def test_wrong_entrypoint_rejects(self):
        path=self.output/'fixture/RESULT.json'
        data=json.loads(path.read_text());data['command'][4]='/old/persistent-v1/server.jl'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'entrypoint'):
            self.reader.inspect_fixture(self.output)

    def test_wrong_flags_rejects(self):
        path=self.output/'fixture/RESULT.json'
        data=json.loads(path.read_text());data['command'][1]='--startup-file=yes'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'Startup flags'):
            self.reader.inspect_fixture(self.output)

    def test_stale_completion_rejects(self):
        path=self.output/'fixture/point-01/complete.toml'
        path.write_text(path.read_text().replace('sequence = 2','sequence = 1'))
        with self.assertRaisesRegex(ValueError,'Completion identity'):
            self.reader.inspect_fixture(self.output)

    def test_leaked_console_rejects(self):
        path=self.output/'fixture/point-01/fresh.toml'
        path.write_text(path.read_text().replace('console_had_poison = false','console_had_poison = true'))
        with self.assertRaisesRegex(ValueError,'console state'):
            self.reader.inspect_fixture(self.output)


if __name__=='__main__':unittest.main()
