"""Domain, normalization and stale evidence checks for prospective width pilot."""
from pathlib import Path
import sys

import numpy as np
import pytest

BASE=Path(__file__).parents[1]/'benchmarks/edge-transfer'
sys.path.insert(0,str(BASE))
import edge_transfer as study


def rows():
    result=[]
    for width,recipe,edge in study.ARMS:
        means={f'{a}:{b}':.02 for a,b in study.prior.fixed.WINDOWS}
        probes=[[0,6.4],[0,-6.4]]
        result.append(dict(width_um=width,recipe=recipe,mesh_edge_um=edge,
            means=means,actual_probes_um=probes,field_proxy=study.field_proxy(means,probes)))
    return result


def test_equal_areal_budget_no_overlap_no_clipping():
    for width in (8,16):
        bulk,edge=study.defects(width,'bulk'),study.defects(width,'edge')
        assert len(bulk)==len(edge)==width//4
        assert len(bulk)/(16*width)==2/128
        assert sorted(p[2] for p in bulk)==sorted(p[2] for p in edge)
        assert 9.375*(width/8)/(width*.05)==23.4375
        for pins in (bulk,edge):
            for _,x,y,rx,ry,angle,epsilon in pins:
                assert abs(x)+rx<width/2 and abs(y)+ry<8
                assert rx==ry==.5 and angle==0 and epsilon==-1
            for a in range(len(pins)):
                for b in range(a):
                    assert np.hypot(pins[a][1]-pins[b][1],pins[a][2]-pins[b][2])>1


def test_snapped_span_and_signed_voltage():
    means={f'{a}:{b}':-.024 for a,b in study.prior.fixed.WINDOWS}
    assert study.field_proxy(means,[[.01,6],[-.02,-6]])['500:800']==-.002
    assert study.normalized(0.,-.1) is None
    assert study.normalized(-.2,.1) is None
    assert study.normalized(1e-6,0.) is None
    assert study.normalized(.1,-.1)==2
    with pytest.raises(ValueError): study.field_proxy(means,[[0,1],[1,1]])


def test_partial_reordered_and_corrupt_decisions_rejected():
    data=rows()
    assert study.decision(data)['sampled_mesh_checks_passed']
    for stale in (data[:-1],list(reversed(data))):
        with pytest.raises(ValueError): study.decision(stale)
    data[0]['field_proxy']['500:800']=float('nan')
    with pytest.raises(ValueError): study.decision(data)


def test_stale_prior_audit_fails_closed(tmp_path):
    (tmp_path/'batch-0').mkdir()
    snapshot=tmp_path/'batch-0/writer-snapshot.json'
    study.write(tmp_path/'point-00.json',dict(value='old'))
    study.write(snapshot,dict(files=study.files(tmp_path)))
    audit=tmp_path.parent/(tmp_path.name+'-audit.json')
    study.write(audit,dict(integrity_passed=True,run_complete=True,completed_points=4,
        writer_sha256=study.sha(snapshot)))
    pin=study.sha(audit)
    study.admit_second(tmp_path,audit,pin)
    study.write(tmp_path/'point-00.json',dict(value='new'))
    with pytest.raises(ValueError,match='Stale'): study.admit_second(tmp_path,audit,pin)


def test_inherited_small_mesh_fails_new_partition_requirement():
    # A regression for the actual preexisting mesh, not just a synthetic bad array.
    # Preserve the failure instead of weakening the new gate after seeing it.
    with pytest.raises(ValueError,match='Invalid finite-volume partition'):
        study.device(8,.25)


def test_nonpartitioning_pre_fix_mesh_is_rejected():
    from types import SimpleNamespace
    mesh=SimpleNamespace(sites=np.array([[0,0],[1,0],[0,1]]),elements=np.array([[0,1,2]]),
        areas=np.array([.2,.2,.2]),voronoi_polygons=[np.array([[0,0],[1,0],[0,1]])]*3,
        edge_mesh=SimpleNamespace(dual_edge_lengths=np.ones(3)))
    with pytest.raises(ValueError,match='Invalid finite-volume partition'):
        study.mesh_quality(SimpleNamespace(mesh=mesh))
