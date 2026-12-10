import json
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]/'benchmarks/paper-reproduction'))
import threshold_validation as study


def rows():
    result = []
    for arm in study.ARMS:
        row = dict(zip(study.KEYS, arm))
        row.update(means={f'{a}:{b}': .004 if row['endpoint'] == 'low' else .03
                          for a, b in study.fixed.WINDOWS}, actual_dt_max=row['dt_max'])
        result.append(row)
    return result


def test_frozen_endpoints_and_all_screens():
    result = study.decide(rows())
    assert result['passed'] and len(result['checks']) == 64
    assert result['conditional_ratio_envelope'] == pytest.approx([11/9, 16/11])
    assert result['brackets_uA'] == {'2': [7.734375, 8.4375], '117': [10.3125, 11.25]}


@pytest.mark.parametrize('case', ['missing', 'reordered', 'stale_current', 'stale_window', 'nonfinite', 'cap'])
def test_invalid_or_stale_inputs_never_score(case):
    data = rows()
    if case == 'missing': data.pop()
    elif case == 'reordered': data[0], data[1] = data[1], data[0]
    elif case == 'stale_current': data[1]['current_uA'] = 9.375
    elif case == 'stale_window': data[0]['means']['500:799'] = data[0]['means'].pop('500:800')
    elif case == 'nonfinite': data[0]['means']['500:800'] = np.nan
    else: data[8]['actual_dt_max'] = .01
    with pytest.raises(ValueError): study.decide(data)


def test_frozen_scientific_failure_has_no_bracket_or_ratio():
    data = rows()
    data[1]['means']['500:800'] = .02
    data[1]['means']['600:700'] = .01
    result = study.decide(data)
    assert not result['passed'] and {'1_margin', '1_blocks', '1_range', '1_duration'} <= set(result['failed'])
    assert result['brackets_uA'] is result['conditional_ratio_envelope'] is None


def test_inactive_control_fails_qualification():
    data = rows()
    for row in data[:2]: row['actual_dt_max'] = .002
    result = study.decide(data)
    assert not result['passed'] and result['failed'] == ['2_active_dt']


def test_control_error_does_not_hide_behind_correct_threshold_side():
    data = rows()
    for key in data[4]['means']: data[4]['means'][key] = .012
    result = study.decide(data)
    assert result['failed'] == ['4_control']


def test_diagnostic_thresholds_do_not_change_primary_decision():
    result = study.decide(rows())
    assert result['passed']
    assert result['diagnostics']['0.01']['points'][1]['primary_high']
    assert not result['diagnostics']['0.04']['points'][1]['primary_high']
    assert result['diagnostics']['0.01']['sampled_brackets'][0]['bracket_uA'] is not None
    assert result['diagnostics']['0.04']['sampled_brackets'][0]['bracket_uA'] is None


def test_snapshot_excludes_only_writer_snapshots(tmp_path):
    (tmp_path/'batch-0').mkdir()
    (tmp_path/'ledger.json').write_text('{}')
    (tmp_path/'batch-0/writer-snapshot.json').write_text('{}')
    assert set(study.files(tmp_path)) == {'ledger.json'}


def test_persisted_failed_batch_cannot_be_resumed(tmp_path, monkeypatch):
    monkeypatch.setattr(study, 'preflight', lambda seal: None)
    monkeypatch.setattr(study.resource, 'setrlimit', lambda *args: None)
    (tmp_path/'ledger.json').write_text(json.dumps(dict(status='failed', rows=[{}]*6)))
    with pytest.raises(ValueError, match='Cannot resume'):
        study.worker(tmp_path, 1, 'test')


@pytest.mark.parametrize('case', ['complete', 'failed_wrapper', 'stale_receipt', 'changed_output'])
def test_second_batch_requires_completed_independent_receipt(tmp_path, case):
    root = tmp_path/'raw'
    (root/'batch-0').mkdir(parents=True)
    (root/'ledger.json').write_text('{}')
    snapshot = root/'batch-0/writer-snapshot.json'
    study.write(snapshot, dict(files=study.files(root)))
    audit = tmp_path/'receipt.json'
    study.write(audit, dict(integrity_passed=True, run_complete=case != 'failed_wrapper',
        completed_points=6, writer_sha256=study.sha(snapshot)))
    pin = study.sha(audit)
    if case == 'stale_receipt': audit.write_text('{}')
    if case == 'changed_output': (root/'ledger.json').write_text('{"changed": true}')
    if case == 'complete': study.admit_second_batch(root, audit, pin)
    else:
        with pytest.raises(ValueError): study.admit_second_batch(root, audit, pin)
