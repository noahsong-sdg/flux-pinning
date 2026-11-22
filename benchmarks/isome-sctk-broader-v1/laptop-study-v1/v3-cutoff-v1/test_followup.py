"""Offline metadata-only regressions; no Julia or Tc solver."""
import ast
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import read_results as r
import run


class Tests(unittest.TestCase):
    def test_high_cutoff_pass_old20_diagnostic(self):
        intervals=[[1,1.04],[1,1.04],[2,2.04],[2.01,2.05],[2.05,2.09],[2.04,2.08]]
        self.assertEqual(r.reference(intervals),[2,2.09])
        self.assertEqual(intervals[:2],[[1,1.04],[1,1.04]])

    def test_cutoff_grid_union_missing_gates(self):
        valid=[[1,1.04]]*6
        self.assertIsNone(r.reference(valid[:4]+[None,valid[5]]))
        self.assertIsNone(r.reference(valid[:4]+[[1.2,1.24]]*2))
        self.assertIsNone(r.reference(valid[:3]+[[1.2,1.24]]+valid[4:]))
        self.assertIsNone(r.reference([[1,1.04]]*2+[[1,1.14],[1,1.14],[1.24,1.38],[1.24,1.38]]))

    def test_foreign_case_rejected_before_numerics(self):
        row=dict(material='Nb',mu_AD=.1,grid_points=200,cutoff_factor=20.)
        with patch.object(r,'read',return_value=row):
            with self.assertRaises(ValueError):r.case(Path('/fixture'),1,1)

    def test_stale_source_refused(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);file=root/'search.jl';file.write_text('changed')
            (root/'SOURCES.json').write_text(json.dumps({str(file):'0'*64}))
            with patch.object(run,'ROOT',root):
                with self.assertRaises(ValueError):run.verify()

    def test_fixed_settings_and_original_sources_preserved(self):
        self.assertEqual(r.SETTINGS,((200,20.),(400,20.),(200,40.),(400,40.),(200,80.),(400,80.)))
        source=(r.ROOT/'search.jl').read_text();self.assertIn('function main(output)',source);self.assertIn('main(ARGS[1])',source);self.assertNotIn('SETTINGS=',source.replace('FOLLOW_SETTINGS=',''))
        for name in ('run.py','read_results.py','test_followup.py'):ast.parse((r.ROOT/name).read_text())


if __name__=='__main__':unittest.main()
