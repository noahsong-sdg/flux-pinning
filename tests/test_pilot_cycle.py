import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from compact_cycle import Projection, compact_recording, retain_full
from pilot_cycle import load_fields
from tdgl.solver.runner import DataHandler


def test_full_state_retention_boundaries():
    assert retain_full(0,0,12048,100000)
    assert retain_full(100000,900,12048,100000)
    assert retain_full(100500,12048.001,12048,100000)
    assert retain_full(100001,12048.001,12048,100000)
    assert not retain_full(500,5,12048,100000)


def test_wrapper_restores_after_error_and_does_not_mutate():
    from types import SimpleNamespace
    sites=np.array([[-16.,-8.],[16.,-8.],[16.,8.],[-16.,8.]])
    tri=np.array([[0,1,2],[0,2,3]])
    edges=np.array([[0,1],[1,2],[2,3],[0,3]])
    lengths=np.linalg.norm(np.diff(sites[edges],axis=1)[:,0],axis=1)
    device=SimpleNamespace(mesh=SimpleNamespace(sites=sites,elements=tri,
        edge_mesh=SimpleNamespace(edges=edges,edge_lengths=lengths)),probe_point_indices=np.array([0,2]))
    mu=2*sites[:,0]+3*sites[:,1]
    data=dict(psi=np.ones(4,dtype=complex),mu=mu,
              normal_current=-np.diff(mu[edges],axis=1).ravel()/lengths)
    before={k:v.copy() for k,v in data.items()}
    p=Projection(sites,tri,np.array([0,2]),edges,lengths)
    result=p(data)
    assert np.allclose(result['density'],1)
    assert np.allclose(result['field'],[-2,-3])
    assert all(np.array_equal(v,before[k]) for k,v in data.items())
    original=DataHandler.save_time_step
    with pytest.raises(RuntimeError):
        with compact_recording(device,144):
            assert DataHandler.save_time_step is not original
            raise RuntimeError('fixture')
    assert DataHandler.save_time_step is original


def test_stale_or_incomplete_artifact_is_never_scored(tmp_path):
    (tmp_path/'ledger.json').write_text('{"status":"failed"}')
    with pytest.raises(ValueError,match='incomplete'):
        load_fields(tmp_path)
    (tmp_path/'ledger.json').write_text('{"status":"complete","files":{"old.npz":{"sha256":"stale"}}}')
    (tmp_path/'old.npz').write_bytes(b'stale fixture')
    with pytest.raises(ValueError,match='Changed saved'):
        load_fields(tmp_path)


def test_registration_and_cross_registration_are_enforced(tmp_path):
    import hashlib
    import json
    from pilot_cycle import check_freeze
    source=tmp_path/'source.py'
    source.write_text('original')
    freeze=tmp_path/'freeze.json'
    freeze.write_text(json.dumps({'files':{str(source):hashlib.sha256(source.read_bytes()).hexdigest()}}))
    check_freeze(freeze)
    source.write_text('edited')
    with pytest.raises(ValueError,match='Frozen input changed'):
        check_freeze(freeze)
    (tmp_path/'ledger.json').write_text('{"status":"complete","files":{}}')
    (tmp_path/'provenance.json').write_text('{"freeze_sha256":"older-registration"}')
    with pytest.raises(ValueError,match='different registration'):
        load_fields(tmp_path,freeze)
