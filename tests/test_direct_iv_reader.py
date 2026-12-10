"""Synthetic reader regressions: no new mesh, raw physics, or TDGL execution."""
import copy
import importlib.util
from pathlib import Path
import sys

import pytest

FILE = Path(__file__).parents[1]/'benchmarks/direct-iv-pair/audit_direct_iv.py'
spec = importlib.util.spec_from_file_location('independent_direct_iv', FILE)
reader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = reader
spec.loader.exec_module(reader)


def points():
    rows = []
    for layout,currents in reader.GRID.items():
        for n,current in enumerate(currents):
            for control,(edge,cap) in reader.CONTROLS.items():
                value = (.004,.004,.03)[n]
                means = {w:value for w in ('100:400','500:800','500:600','600:700','700:800')}
                rows.append(dict(metadata=dict(layout_index=layout,current_uA=current,arm=control,
                    mesh_edge_um=edge,dt_max=cap),raw=dict(means=means,dt_max=min(cap,.01))))
    return rows


@pytest.mark.parametrize('labels,status,bounds',[
    ('LAH','identifiable',[1,3]),('LLH','identifiable',[2,3]),('LHH','identifiable',[1,2]),
    ('HLA','incompatible_sampled_order',None),('ALA','unbracketed',None),
    ('AHH','unbracketed',None),('ALH','incompatible_sampled_order',None),
    ('LHA','incompatible_sampled_order',None)])
def test_pattern_precedence(labels,status,bounds):
    hull = {'L':[.004,.005],'A':[.019,.021],'H':[.03,.04]}
    result = reader.interval([1,2,3],[hull[x] for x in labels])
    assert result['status'] == status and result['interval_uA'] == bounds


@pytest.mark.parametrize('value,label',[(.02,'A'),(.02-1e-10,'A'),(.02+1e-10,'H'),
    (-1e-10,'L'),(-2e-10,'A'),(.02-2e-10,'L')])
def test_ties_and_polarity(value,label):
    assert reader.interval([1],[[value,value]])['labels'] == [label]


@pytest.mark.parametrize('hull,expected',[
    ([.004,.005],[]),([.03,.04],[]),
    ([-2e-10,.005],['unexpected_negative']),
    ([.019,.021],['control_disagreement']),
    ([.02,.021],['threshold_band']),
    ([.019,.02+1e-10],['control_disagreement','threshold_band']),
    ([-2e-10,.02],['unexpected_negative','threshold_band']),
    ([-2e-10,.03],['unexpected_negative','control_disagreement'])])
def test_ambiguity_causes_retained(hull,expected):
    result = reader.interval([1],[hull])
    assert result['ambiguity_causes'] == [expected]
    reader.compare(result,dict(result))
    changed = dict(result,ambiguity_causes=[['wrong']])
    with pytest.raises(AssertionError): reader.compare(result,changed)


def test_full_matrix_and_known_late_ambiguity():
    rows = points(); result = reader.summarize(rows)
    assert len(result['mean_checks']) == 24 and all(result['activity_checks'].values())
    assert result['status'] == 'resolved_sampled_separation' and result['temporal_qualified']
    assert result['windows']['100:400']['layouts']['117']['width_uA'] == .46875
    for p in rows:
        if p['metadata']['layout_index'] == 2:
            n = reader.GRID[2].index(p['metadata']['current_uA'])
            p['raw']['means']['500:800'] = .019 if n == 0 and p['metadata']['arm'] == 'mesh' else .021
    result = reader.summarize(rows)
    assert result['status'] == 'resolved_sampled_separation' and not result['temporal_qualified']
    assert result['windows']['500:800']['layouts']['2']['labels'] == ['A','H','H']
    assert result['windows']['500:800']['conditional_sampled_transition_ratio'] is None


@pytest.mark.parametrize('failure',['inactive','mean'])
def test_failed_shared_gate_suppresses_both_ratios(failure):
    rows = points()
    target = next(p for p in rows if p['metadata']['layout_index'] == 2
        and p['metadata']['current_uA'] == 8.90625 and p['metadata']['arm'] == 'reference')
    if failure == 'inactive': target['raw']['dt_max'] = .003
    else: target['raw']['means']['500:800'] += .006
    result = reader.summarize(rows)
    assert not result['shared_gates_passed'] and result['status'] == 'unresolved'
    assert all(w['conditional_sampled_transition_ratio'] is None for w in result['windows'].values())


@pytest.mark.parametrize('failure',['missing','duplicate','cap','nonfinite','unknown'])
def test_invalid_matrix_raises(failure):
    rows = points()
    if failure == 'missing': rows.pop()
    if failure == 'duplicate': rows[-1] = copy.deepcopy(rows[0])
    if failure == 'cap': rows[0]['raw']['dt_max'] = .2
    if failure == 'nonfinite': rows[0]['raw']['means']['100:400'] = float('nan')
    if failure == 'unknown': rows[0]['metadata']['current_uA'] = 9.375
    with pytest.raises(AssertionError): reader.summarize(rows)


def test_stale_manifest_and_decision_mismatch(tmp_path):
    artifact = tmp_path/'input'; artifact.write_text('frozen')
    seal = tmp_path/'seal.json'
    seal.write_text(__import__('json').dumps(dict(sha256={'input':reader.sha(artifact)})))
    reader.manifest(seal,tmp_path)
    artifact.write_text('changed')
    with pytest.raises(AssertionError): reader.manifest(seal,tmp_path)
    with pytest.raises(AssertionError): reader.compare({'status':'unresolved'},{'status':'resolved_sampled_separation'})
    with pytest.raises(AssertionError): reader.compare({'ratio':None},{'ratio':[1.4,1.4]})


def test_exact_overlap_nonuniform_known_signal():
    from audit_fixed_current import window_means
    import numpy as np
    means = window_means(np.array([100.,100.,200.,100.,100.,100.,100.]),
                         np.array([.01,.01,.03,.04,.02,.04,.06]))
    assert means['100:400'] == pytest.approx(7/300)
    assert means['500:800'] == pytest.approx(.04)


def test_historical_stale_files_fail_before_raw_inspection(monkeypatch,tmp_path):
    import json
    base = tmp_path/'benchmarks/direct-iv-pair'; base.mkdir(parents=True)
    (base/'registration.json').write_text('{}')
    receipt = tmp_path/'old.json'
    receipt.write_text(json.dumps(dict(integrity_passed=True,run_complete=True,
        completed_points=12,files={'archive.h5':{'sha256':'old','bytes':4}})))
    # Route only the fixed external receipt; source paths keep normal pathlib semantics.
    original_path = reader.Path
    monkeypatch.setattr(reader,'Path',lambda value: receipt if value == '/work/project/threshold-validation-first-reader-batch-1.json' else original_path(value))
    monkeypatch.setattr(reader,'sha',lambda p: reader.SCIENCE if p.name == 'registration.json' else reader.OLD_SHA)
    monkeypatch.setattr(reader,'manifest',lambda *args: {})
    monkeypatch.setattr(reader,'protected',lambda *args: None)
    monkeypatch.setattr(reader,'files',lambda *args: {'archive.h5':{'sha256':'changed','bytes':4}})
    with pytest.raises(AssertionError): reader.historical(tmp_path)


def test_legacy_integrity_cwd_restored_on_failure(monkeypatch,tmp_path):
    monkeypatch.chdir(tmp_path)
    def failed():
        assert Path.cwd() == Path('/work/project')
        raise RuntimeError('injected integrity failure')
    monkeypatch.setattr(reader,'legacy_preserved',failed)
    with pytest.raises(RuntimeError,match='injected integrity failure'): reader.protected(tmp_path)
    assert Path.cwd() == tmp_path
