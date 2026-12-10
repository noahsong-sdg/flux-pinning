"""Frozen matched-control decision and stale persisted receipt regressions."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).parents[1]/'benchmarks/edge-bulk-pilot'))
import study


def rows():
    result=[]
    for n,arm in enumerate(study.ARMS):
        recipe,control,edge,cap=arm
        means={f'{a}:{b}':dict(clean=.04,bulk=.03,edge=.02)[recipe]
               for a,b in study.prior.fixed.WINDOWS}
        probes=[[0,6.4],[0,-6.4]]
        result.append(dict(zip(study.KEYS,arm))|dict(index=n,means=means,
            actual_probes_um=probes,actual_dt_max=cap,
            field_proxy=study.field_proxy(means,probes)))
    return result


def test_qualified_direction_requires_all_controls():
    data=rows()
    result=study.decision(data)
    assert result['numerical_qualification']=='passed'
    assert result['direction']=='edge_lower'
    assert len(result['voltage_checks'])==8 and len(result['timestep_active'])==3
    data[7]['means']['500:800']+=.1
    data[7]['field_proxy']=study.field_proxy(data[7]['means'],data[7]['actual_probes_um'])
    assert study.decision(data)['numerical_qualification']=='failed'
    assert study.decision(data)['direction']=='unresolved'


def test_inactive_timestep_is_inconclusive_not_passed():
    data=rows(); data[1]['actual_dt_max']=.0015
    assert study.decision(data)['numerical_qualification']=='inconclusive'
    assert study.decision(data)['direction']=='unresolved'


def test_partial_reordered_corrupt_or_over_cap_rejected():
    data=rows()
    for stale in (data[:-1],list(reversed(data))):
        with pytest.raises(ValueError): study.decision(stale)
    data[0]['actual_dt_max']=.004
    with pytest.raises(ValueError): study.decision(data)
    data=rows(); data[0]['field_proxy']['500:800']=float('nan')
    with pytest.raises(ValueError): study.decision(data)


def test_recipe_budget_and_saved_geometry_identity():
    assert len(study.defects(8,'bulk'))==len(study.defects(8,'edge'))==2
    assert study.defects(8,'clean')==[]
    for edge,sites in ((.25,6966),(.20,10914)):
        d=study.device(edge)
        assert len(d.mesh.sites)==sites
        # Historical area discrepancy is explicitly diagnostic in this new pilot.
        assert abs(study.mesh_quality(d)['area_relative_mismatch'])>1e-8


def test_stale_receipt_rejected_before_second_batch(tmp_path):
    (tmp_path/'batch-0').mkdir()
    snapshot=tmp_path/'batch-0/writer-snapshot.json'
    study.write(tmp_path/'point-00.json',dict(value='old'))
    study.write(snapshot,dict(files=study.files(tmp_path)))
    audit=tmp_path.parent/(tmp_path.name+'-audit.json')
    study.write(audit,dict(integrity_passed=True,run_complete=True,completed_points=5,
                         writer_sha256=study.sha(snapshot)))
    pin=study.sha(audit)
    study.admit_second(tmp_path,audit,pin)
    study.write(tmp_path/'point-00.json',dict(value='changed'))
    with pytest.raises(ValueError,match='Stale'): study.admit_second(tmp_path,audit,pin)


def test_signed_normalization_and_snapped_span():
    means={f'{a}:{b}':-.024 for a,b in study.prior.fixed.WINDOWS}
    assert study.field_proxy(means,[[0,6],[0,-6]])['500:800']==-.002
    assert study.normalized(1e-6,0) is None
    assert study.normalized(.1,-.1)==2
