"""Frozen interval decisions and execution boundaries; no physical integration."""
from contextlib import nullcontext
import itertools
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]/'benchmarks/direct-iv-pair'))
import direct_iv as d


def rows():
    receipt = d.ROOT/d.PLAN['historical_reuse']['reader_host_relative']
    result = [r['metadata'] for r in json.loads(receipt.read_text())['points']]
    for n, arm in enumerate(d.NEW):
        result.append(dict(zip(d.KEYS, arm)) | dict(index=n,
            means={f'{a}:{b}': .03 if arm[1] == 2 else .01 for a,b in d.prior.fixed.WINDOWS},
            actual_dt_max=min(.01, arm[-1])))
    return result


@pytest.mark.parametrize('labels', list(itertools.product('LAH', repeat=3)))
def test_all_label_patterns(labels):
    # Enumerated accepted and missing-sign patterns independently specify the decision.
    accepted = {'LLH': [2,3], 'LHH': [1,2], 'LAH': [1,3]}
    missing = {'LLL','LLA','LAL','LAA','ALL','ALA','AAL','AAA','AAH','AHA','AHH','HAA','HAH','HHA','HHH'}
    text = ''.join(labels)
    expected = 'identifiable' if text in accepted else 'unbracketed' if text in missing else 'incompatible_sampled_order'
    hulls = [[{'L':.005,'A':.02,'H':.03}[x]]*2 for x in labels]
    result = d.interval([1,2,3], hulls)
    assert result['status'] == expected
    assert result['interval_uA'] == accepted.get(text)


@pytest.mark.parametrize('hull,label', [([0,.02-1e-10],'A'),([.02+1e-10,.03],'H'),
    ([-1e-10,.01],'L'),([-2e-10,.01],'A'),([.019,.021],'A')])
def test_threshold_ties_polarity_and_disagreement(hull,label):
    result = d.interval([1,2,3], [[.001,.001],hull,[.04,.04]])
    assert result['labels'][1] == label
    assert bool(result['ambiguity_causes'][1]) == (label == 'A')


def test_producer_exact_overlap_known_nonuniform_signal():
    result = d.prior.fixed.summarize(np.array([100.,100.,200.,100.,100.,100.,100.]),
                                   np.array([.01,.01,.03,.04,.02,.04,.06]))
    assert result['100:400'] == pytest.approx(7/300)
    assert result['500:800'] == pytest.approx(.04)


def test_frozen_plan_and_real_historical_ambiguity():
    d.preflight()
    result = d.decide(rows())
    assert len(result['mean_checks']) == 24
    assert result['status'] == 'resolved_sampled_separation'
    assert result['windows']['100:400']['layouts']['2']['labels'] == ['L','A','H']
    assert result['windows']['100:400']['layouts']['2']['width_uA'] == 1.171875
    assert result['windows']['100:400']['layouts']['117']['width_uA'] == .46875
    assert not result['temporal_qualified']
    assert result['windows']['500:800']['layouts']['2']['interval_uA'] is None


@pytest.mark.parametrize('change', ['mean','activity'])
def test_failed_shared_gate_suppresses_ratios(change):
    data = rows()
    if change == 'mean': data[14]['means']['500:800'] = .05
    else: data[12]['actual_dt_max'] = .003
    result = d.decide(data)
    assert result['status'] == 'unresolved' and not result['shared_gates_passed']
    for w in result['windows'].values():
        assert w['accepted_intervals_uA'] is None and w['conditional_sampled_transition_ratio'] is None


@pytest.mark.parametrize('change',['none','inactive','mean','negative','tie'])
def test_producer_and_independent_decisions_agree(change):
    import audit_direct_iv as independent
    data=rows()
    if change=='inactive': data[12]['actual_dt_max']=.003
    if change=='mean': data[14]['means']['500:800']=.05
    if change=='negative': data[15]['means']['100:400']=-.001
    if change=='tie': data[16]['means']['100:400']=.02
    points=[dict(metadata=r,raw=dict(means=r['means'],dt_max=r['actual_dt_max'])) for r in data]
    result=d.decide(data)
    independent.compare(result,independent.summarize(points))
    json.dumps(result,allow_nan=False)


@pytest.mark.parametrize('change', ['missing','stale','nan','cap'])
def test_bad_matrix_is_invalid(change):
    data = rows()
    if change == 'missing': data.pop()
    elif change == 'stale': data[-1]['current_uA'] = 11.25
    elif change == 'nan': data[-1]['means']['100:400'] = float('nan')
    else: data[-1]['actual_dt_max'] = .004
    with pytest.raises(ValueError): d.decide(data)


def test_prior_admission_requires_complete_fresh_receipt(tmp_path):
    folder = tmp_path/'batch-0'; folder.mkdir()
    point = tmp_path/'point.json'; d.write(point,dict(value=1))
    writer = folder/'writer-snapshot.json'; d.write(writer,dict(files=d.files(tmp_path)))
    receipt = tmp_path.parent/(tmp_path.name+'-receipt.json')
    valid = dict(integrity_passed=True, run_complete=True, completed_new_points=3,
                 completed_points=15,writer_sha256=d.sha(writer),executable_sha256='test',science_sha256=d.SCIENCE)
    d.write(receipt,valid); d.admit_previous(tmp_path,receipt,d.sha(receipt),'test')
    d.write(receipt,valid|dict(run_complete=False))
    with pytest.raises(ValueError,match='incomplete'): d.admit_previous(tmp_path,receipt,d.sha(receipt),'test')
    d.write(receipt,valid|dict(executable_sha256='stale'))
    with pytest.raises(ValueError,match='another registration'): d.admit_previous(tmp_path,receipt,d.sha(receipt),'test')
    d.write(receipt,valid); d.write(point,dict(value=2))
    with pytest.raises(ValueError,match='Stale'): d.admit_previous(tmp_path,receipt,d.sha(receipt),'test')


@pytest.mark.parametrize('mode',['deadline','cancellation','failed'])
def test_run_closes_and_preserves_failed_fake_child(tmp_path,monkeypatch,mode):
    import utc_deadline
    output=tmp_path/'new'; calls=[]
    monkeypatch.setattr(d,'OUT',output)
    monkeypatch.setattr(d,'preflight',lambda *_:None)
    monkeypatch.setattr(d,'preserved',lambda:calls.append('preserved'))
    monkeypatch.setattr(d,'historical',lambda:{})
    monkeypatch.setattr(d.resource,'setrlimit',lambda *_:None)
    def supervise(command,seconds,record,**kwargs):
        assert '--worker' in command and 0 < seconds <= 3280
        d.write(record,dict(status='interrupted' if mode=='cancellation' else mode))
        if mode=='cancellation': raise KeyboardInterrupt()
        return 124 if mode=='deadline' else 1
    monkeypatch.setattr(utc_deadline,'supervise',supervise)
    if mode=='cancellation':
        with pytest.raises(KeyboardInterrupt): d.run(0,'fake',None)
    else: assert d.run(0,'fake',None) == (124 if mode=='deadline' else 1)
    writer=json.loads((output/'batch-0/writer-snapshot.json').read_text())
    assert writer['preserved'] and calls==['preserved','preserved']
    assert writer['child_exit_code'] != 0 and (output/'batch-0/deadline.json').exists()
    assert not (output/'decision.json').exists()


def test_final_worker_pairs_currents_and_serializes_decision(tmp_path,monkeypatch):
    import tdgl
    from tdgl.solution.data import DynamicsData
    from flux_pinning import compact_storage
    data = rows(); old = dict(points=[dict(metadata=r) for r in data[:12]])
    for n in range(3): d.write(tmp_path/f'point-{n:02d}.json',data[12+n])
    d.write(tmp_path/'ledger.json',dict(status='batch_complete',rows=data[12:15]))
    device = SimpleNamespace(mesh=SimpleNamespace(sites=np.ones((2,2)),elements=np.ones((1,3))),
        points=np.array([[0.,6.4],[0.,-6.4]]),probe_point_indices=np.array([0,1]))
    dynamics = SimpleNamespace(dt=np.array([.001,.002]),time=np.array([.001,.003]),
        mu=np.zeros((2,2)),theta=np.zeros((2,2)))
    calls=[]
    def solve(_device,options,**kwargs):
        calls.append(kwargs['terminal_currents']['source'])
        assert kwargs['seed_solution'] is None
        with h5py.File(options.output_file,'x') as f:
            f['epsilon']=np.ones(2)
            for name in ('psi','mu','supercurrent','normal_current','induced_vector_potential'):
                f[f'data/0/{name}']=np.ones(2)
        return SimpleNamespace(dynamics=dynamics)
    def publish(bundle,index):
        path=bundle/f'point-{index:02d}.h5'; (bundle/f'active-{index:02d}.h5').rename(path); return path
    monkeypatch.setattr(d,'preflight',lambda *_:None)
    monkeypatch.setattr(d,'historical',lambda:old)
    monkeypatch.setattr(d.resource,'setrlimit',lambda *_:None)
    monkeypatch.setattr(d.prior,'load_shared',lambda *_:device)
    monkeypatch.setattr(d.storage,'initialize',lambda *_:None)
    monkeypatch.setattr(d.storage,'publish',publish)
    monkeypatch.setattr(tdgl,'solve',solve)
    monkeypatch.setattr(compact_storage,'compact_recorder',nullcontext)
    monkeypatch.setattr(DynamicsData,'from_hdf5',lambda *_:dynamics)
    monkeypatch.setattr(d.retained,'trace',lambda *_:(dynamics.dt,np.zeros(2)))
    monkeypatch.setattr(d.prior.fixed,'summarize',lambda *_:{f'{a}:{b}':.01 if calls[-1]==10.78125 else .03 for a,b in d.prior.fixed.WINDOWS})
    monkeypatch.setattr(d.prior.fixed,'source_prefix_mean',lambda *_:0.)
    d.worker(tmp_path,1,'fake-executable')
    assert calls == [10.78125,8.90625,10.78125]
    assert json.loads((tmp_path/'ledger.json').read_text())['status'] == 'complete'
    assert json.loads((tmp_path/'decision.json').read_text())['status'] == 'resolved_sampled_separation'
