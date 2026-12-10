import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

HERE = Path(__file__).parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location('threshold_reader', HERE/'audit_threshold_validation.py')
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


def rows():
    result = []
    for arm, layout, current, side, edge, cap in reader.ARMS:
        result.append(dict(metadata=dict(arm=arm, layout_index=layout, current_uA=current,
            endpoint=side, mesh_edge_um=edge, dt_max=cap), raw=dict(
            means={key: .004 if side == 'low' else .03 for key in reader.WINDOWS}, dt_max=cap)))
    return result


def test_all_endpoints_controls_and_conditional_ratio():
    result = reader.decision(rows())
    assert result['passed'] and len(result['checks']) == 64
    assert result['conditional_ratio_envelope'] == pytest.approx([11/9, 16/11])
    assert all(item['reference_exceeds_control_cap'] for item in result['timestep_activity'])
    assert all(item['bracket_uA'] for item in result['diagnostics']['0.01']['sampled_brackets'])
    assert all(item['bracket_uA'] is None for item in result['diagnostics']['0.04']['sampled_brackets'])


@pytest.mark.parametrize('change', ['missing', 'stale_current', 'stale_side', 'nonfinite'])
def test_missing_or_stale_endpoint_never_qualifies(change):
    data = rows()
    if change == 'missing': data.pop()
    elif change == 'stale_current': data[1]['metadata']['current_uA'] = 9.375
    elif change == 'stale_side': data[0]['metadata']['endpoint'] = 'high'
    else: data[0]['raw']['means']['500:800'] = np.nan
    with pytest.raises(AssertionError): reader.decision(data)


def test_failed_high_endpoint_or_negative_voltage_never_produces_ratio():
    data = rows()
    data[1]['raw']['means']['500:800'] = -.03
    result = reader.decision(data)
    assert not result['passed'] and result['conditional_ratio_envelope'] is None
    assert '1_margin' in result['failed']


def test_control_and_temporal_failure_are_separate():
    data = rows()
    data[8]['raw']['means']['500:800'] = .014
    data[3]['raw']['means']['500:600'] = .06
    result = reader.decision(data)
    assert {'8_control', '8_duration', '3_range'} <= set(result['failed'])


def test_inactive_timestep_check_is_reported_without_fabricating_activity():
    data = rows()
    data[0]['raw']['dt_max'] = .002
    data[1]['raw']['dt_max'] = .002
    result = reader.decision(data)
    assert not result['timestep_activity'][1]['reference_exceeds_control_cap']
    assert '2_active_dt' in result['failed']


def test_activity_requires_one_reference_endpoint_per_layout_not_both():
    data = rows()
    data[0]['raw']['dt_max'] = .002
    data[2]['raw']['dt_max'] = .002
    assert reader.decision(data)['passed']


def test_control_cap_is_raw_invariant():
    data = rows()
    data[8]['raw']['dt_max'] = .004
    with pytest.raises(AssertionError): reader.decision(data)
