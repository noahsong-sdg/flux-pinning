import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import read_results as reader
import run


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.patch=patch.object(reader,'ROOT',self.root);self.patch.start();self.addCleanup(self.patch.stop)
        (self.root/'driver.jl').write_text('driver')
        (self.root/'released-runtests.jl').write_text('released')
        self.pin()
        for name in ('baseline','patched'): self.fixture(name)

    def pin(self):
        pins={str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in self.root.rglob('*') if p.is_file() and p.name!='SOURCES.json' and 'results' not in p.parts}
        (self.root/'SOURCES.json').write_text(json.dumps(pins))

    def fixture(self,name):
        folder=self.root/'results'/name;folder.mkdir(parents=True)
        source=self.root/name/'vendor/IsoME/src/IsoME.jl';source.parent.mkdir(parents=True)
        source.write_text(name)
        testpath=source.parent.parent/'test/runtests.jl';testpath.parent.mkdir()
        testpath.write_text('released')
        runtime=dict(pid=42,julia='1.10.10',julia_threads=1,blas_threads=1,
                     module_path=str(source.resolve()),module_sha256=reader.sha(source),
                     driver_sha256=reader.sha(self.root/'driver.jl'),test_sha256=reader.sha(testpath),
                     cache_field_present=name=='patched',cache_default_false=True)
        def toml(data):return '\n'.join(k+' = '+json.dumps(v) for k,v in data.items())+'\n'
        (folder/'RUNTIME.toml').write_text(toml(runtime))
        complete=dict(passed=True,test_counts=[6,0,0,0,0,0,0,0],module_sha256=reader.sha(source),test_sha256=reader.sha(testpath))
        (folder/'COMPLETE.toml').write_text(toml(complete))
        command=['julia','--startup-file=no','--history-file=no','--compiled-modules=no','--color=no',
                 '--project='+str(self.root/name/'env'),str(self.root/'driver.jl'),name,str(folder)]
        host=dict(accepted=True,returncode=0,cleanup_verified=True,elapsed_seconds=10,pid=42,command=command,advisory_memory={})
        (folder/'HOST.json').write_text(json.dumps(host))
        (folder/'console.log').write_text('| 0 | 1.0 |\n| 1 | 0.5 |\nTest Summary: | Pass Total Time\nIsoME.jl | 6 6 1s\n')
        self.pin()

    def test_complete_pair(self):
        self.assertTrue(reader.compare()['compatible'])

    def test_missing_completion(self):
        (self.root/'results/baseline/COMPLETE.toml').unlink()
        with self.assertRaises(FileNotFoundError):reader.arm('baseline')

    def test_failed_parent_and_stale_pid(self):
        p=self.root/'results/baseline/HOST.json';data=json.loads(p.read_text())
        for change in ({'accepted':False},{'returncode':1},{'cleanup_verified':False},{'pid':43},{'elapsed_seconds':1800}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                p.write_text(json.dumps(dict(data,**change)));reader.arm('baseline')

    def test_source_change(self):
        (self.root/'driver.jl').write_text('changed')
        with self.assertRaises(ValueError):reader.arm('baseline')

    def test_stale_runtime(self):
        p=self.root/'results/baseline/RUNTIME.toml';text=p.read_text()
        p.write_text(text.replace('module_path = ', 'old_module_path = '))
        with self.assertRaises(KeyError):reader.arm('baseline')

    def test_cache_default_must_be_false(self):
        p=self.root/'results/patched/RUNTIME.toml';p.write_text(p.read_text().replace('cache_default_false = true','cache_default_false = false'))
        with self.assertRaises(ValueError):reader.arm('patched')

    def test_rows_must_match(self):
        p=self.root/'results/patched/console.log';p.write_text(p.read_text().replace('0.5','0.6'))
        with self.assertRaises(ValueError):reader.compare()

    def test_native_failure_is_not_numerical_health(self):
        p=self.root/'results/baseline/console.log';p.write_text(p.read_text()+'Convergence not achieved within 5000 iterations\n')
        result=reader.arm('baseline')
        self.assertTrue(result['suite_passed']);self.assertFalse(result['numerical_health_passed'])
        with self.assertRaises(ValueError):run.baseline_gate()


if __name__=='__main__':unittest.main()
