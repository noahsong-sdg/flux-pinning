"""Offline metadata/input tests only, no Julia/ME/nonlinear solve."""
import ast
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import read_results as r
import run


class Tests(unittest.TestCase):
    def test_actual_header_hash_units_positive_domain(self):
        x,y=r.parsed()
        self.assertEqual(len(x),999);self.assertEqual(len(y),999)
        self.assertEqual(x[0],.0200200*4.13566553853599);self.assertEqual(x[-1],20*4.13566553853599)
        self.assertEqual(y[0],0);self.assertGreaterEqual(min(y),0)

    def test_stale_swapped_units_zero_policy_rejected(self):
        original=r.RAW.read_bytes()
        with tempfile.TemporaryDirectory() as name:
            file=Path(name)/'data';file.write_bytes(original)
            with patch.object(r,'RAW',file),patch.object(r,'RAW_SHA','0'*64):
                with self.assertRaises(ValueError):r.parsed()
            changed=original.replace(b'#E (THz)',b'#E (meV)',1);file.write_bytes(changed)
            with patch.object(r,'RAW',file),patch.object(r,'RAW_SHA',r.p.sha(file)):
                with self.assertRaises(ValueError):r.parsed()

    def test_missing_control_or_gap_is_unresolved(self):
        self.assertIsNone(r.reference([[4,4.04],None,[4,4.04]]))
        self.assertIsNone(r.reference([[4,4.04],[4.2,4.24],[4,4.04]]))
        self.assertEqual(r.reference([[4,4.04],[4.01,4.05],[3.99,4.03]]),[3.99,4.05])
        self.assertEqual(r.p.label([4.2,4.3],4.2),'boundary')

    def test_foreign_case_refused(self):
        with patch.object(r,'read',return_value=dict(material='Nb',mu_AD=.1,grid_points=200,cutoff_factor=10.)):
            with self.assertRaises(ValueError):r.case(Path('/fixture'),1,1)

    def test_input_descriptor_stale_conversion_rejected(self):
        x,y=r.parsed();expected=dict(raw_sha256=r.RAW_SHA,raw_bytes=49049,THz_to_meV=r.THZ_MEV,raw_rows=1000,positive_rows=999,first_positive_meV=x[0],raw_omega_max_meV=x[-1],zero_row_omitted=True,amplitude_scale=1.,outside_support='zero')
        with patch.object(r,'read',return_value=expected):self.assertEqual(r.input_descriptor(Path('/fixture')),expected)
        stale=dict(expected,THz_to_meV=1.)
        with patch.object(r,'read',return_value=stale):
            with self.assertRaises(ValueError):r.input_descriptor(Path('/fixture'))

    def test_stale_source_refused(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);file=root/'search.jl';file.write_text('stale')
            (root/'SOURCES.json').write_text(json.dumps({str(file):'0'*64}))
            with patch.object(run,'ROOT',root):
                with self.assertRaises(ValueError):run.verify()

    def test_fixed_settings_guarded_counter_and_python_syntax(self):
        self.assertEqual(r.SETTINGS,((200,10.),(400,10.),(200,20.)))
        source=(r.ROOT/'search.jl').read_text();self.assertIn('function main(output)',source);self.assertIn('main(ARGS[1])',source)
        for name in ('run.py','read_results.py','test_tin.py'):ast.parse((r.ROOT/name).read_text())


if __name__=='__main__':unittest.main()
