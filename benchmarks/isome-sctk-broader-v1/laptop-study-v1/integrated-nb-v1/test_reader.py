import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('reader',ROOT/'read_results.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)


class SavedReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)

    def test_cache_flags(self):
        for arm,flag in (('original',False),('cached',True)):
            r.cache_selection({'cache_scalar_phonons':flag},arm)
            for bad in ({},{'cache_scalar_phonons':not flag},{'cache_scalar_phonons':int(flag)}):
                with self.subTest(arm=arm,bad=bad),self.assertRaises(ValueError):
                    r.cache_selection(bad,arm)

    def runtime_fixture(self):
        p=self.folder
        data={'julia':'1.10.10','julia_threads':1,'blas_threads':1,
              'module_sha256':r.sha(ROOT/'vendor/IsoME/src/IsoME.jl'),
              'entrypoint_sha256':r.sha(ROOT/'driver.jl'),
              'module_path':str((ROOT/'vendor/IsoME/src/IsoME.jl').resolve()),
              'generated_adapter_present':False,'pid':42,'depots':['depot']}
        # All values use TOML's JSON-compatible scalar spelling here.
        lines=[]
        for key,value in data.items():lines.append(key+' = '+json.dumps(value))
        (p/'RUNTIME.toml').write_text('\n'.join(lines)+'\n')
        (p/'SOLVER_SOURCE.jl').write_bytes((ROOT/'vendor/IsoME/src/TcSearch.jl').read_bytes())
        receipt={'accepted':True,'returncode':0,'pid':42,'command':['julia','--startup-file=no',
            '--history-file=no','--compiled-modules=no','--project='+str(ROOT/'env'),str(ROOT/'driver.jl')]}
        (p/'PROCESS.json').write_text(json.dumps(receipt))
        return p

    def test_runtime_and_old_snapshot(self):
        p=self.runtime_fixture();r.runtime(p)
        (p/'SOLVER_SOURCE.jl').write_text('stale generated adapter')
        with self.assertRaisesRegex(ValueError,'snapshot'):r.runtime(p)

    def test_foreign_qualification_runtime(self):
        p=self.runtime_fixture();f=p/'RUNTIME.toml'
        f.write_text(f.read_text().replace(str(ROOT/'vendor/IsoME/src/IsoME.jl'),'/old/vendor/IsoME.jl'))
        with self.assertRaisesRegex(ValueError,'Loaded module path'):r.runtime(p)

    def test_old_generated_method_refused(self):
        p=self.runtime_fixture();f=p/'RUNTIME.toml'
        f.write_text(f.read_text().replace('generated_adapter_present = false','generated_adapter_present = true'))
        with self.assertRaisesRegex(ValueError,'adapter'):r.runtime(p)

    def completion_fixture(self):
        p=self.folder;arms=[]
        for name in ('original','cached'):
            d=p/name;d.mkdir();receipt={'accepted':True,'arm':name}
            (d/'PROCESS.json').write_text(json.dumps(receipt));arms.append(receipt)
        receipt={'accepted':True,'phase':'benchmark','sources':json.loads((ROOT/'SOURCES.json').read_text()),'arms':arms}
        (p/'RESULT.json').write_text(json.dumps(receipt));return p,receipt

    def test_failed_outer_and_mismatched_arms(self):
        p,receipt=self.completion_fixture();r.completion(p,'benchmark',('original','cached'))
        receipt['accepted']=False;(p/'RESULT.json').write_text(json.dumps(receipt))
        with self.assertRaises(ValueError):r.complete_result(p,p/'foreign')
        receipt['accepted']=True;receipt['arms']=[];(p/'RESULT.json').write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError,'arm receipts'):r.completion(p,'benchmark',('original','cached'))

    def test_missing_qualification_completion(self):
        with self.assertRaises(FileNotFoundError):r.qualification(self.folder/'qualify')

    def test_stale_sources_in_outer(self):
        p,receipt=self.completion_fixture();receipt['sources']={}
        (p/'RESULT.json').write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError,'Whole-run'):r.completion(p,'benchmark',('original','cached'))

    def test_original_qualification_is_not_accepted(self):
        prior=ROOT.parent/'current-scalar-v1/qualification-001/qualify'
        self.assertTrue((prior.parent/'RESULT.json').is_file())
        with self.assertRaisesRegex(ValueError,'Whole-run completion'):
            r.qualification(prior)


if __name__=='__main__':unittest.main()
