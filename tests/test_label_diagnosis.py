import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).parents[1]/'benchmarks/paper-reproduction'
spec = importlib.util.spec_from_file_location('label_diagnosis', HERE/'diagnose_released_labels.py')
diagnosis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagnosis)
SOURCE = HERE/'author-release-audit/release/codes/data.py'


@pytest.mark.parametrize('target,depth,required', [(2.8125, 4, True),
    (11.1328125, 7, False), (7.96875, 5, True)])
def test_dyadic_label_history(target, depth, required):
    result = diagnosis.label_path(target)
    assert result['return_iteration'] == depth
    assert result['requires_voltage_tolerance'] is required
    assert result['path'][-1]['current_uA'] == target


def test_unknown_current_remains_missing_and_author_file_unchanged():
    before = SOURCE.read_bytes()
    result = diagnosis.legacy(diagnosis.compiled_search(SOURCE), {7.5: 0.})
    assert result['status'] == 'missing_saved_voltage'
    assert result['missing_current_uA'] == 11.25
    assert result['events'][-1]['missing'] is True
    assert SOURCE.read_bytes() == before


def test_stale_refinement_can_discard_low_voltage_current():
    saved = {7.5: .04, 3.75: .001, 1.875: 0., 5.625: .019}
    plan = (.04, .02, 0., 0., 0., 0., 0.)
    old = diagnosis.legacy(diagnosis.compiled_search(SOURCE), saved, plan)
    fixed = diagnosis.legacy(diagnosis.compiled_search(SOURCE, True), saved, plan)
    assert [event['current_uA'] for event in old['events'][:4]] == [7.5, 3.75, 7.5, 1.875]
    assert [event['current_uA'] for event in fixed['events']] == [7.5, 3.75, 3.75, 5.625]
    assert old['status'] == 'missing_saved_voltage'
    assert fixed['current_uA'] == 5.625


@pytest.mark.parametrize('corrected', [False, True])
def test_limit_return_can_produce_largest_label_without_stale_pair(corrected):
    code = diagnosis.compiled_search(SOURCE, corrected)
    result = diagnosis.legacy(code, {}, (0., .04, 0., 0., 0., 0., .04))
    assert result['current_uA'] == 11.1328125
    assert result['voltage'] == .04 and abs(result['voltage']-.02) > .005
    assert result['stale_pair'] is False
