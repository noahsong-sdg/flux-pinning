from pathlib import Path
import json
import sys
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import resume_modulation as resume


def test_changed_execution_or_prior_seal_prevents_run(monkeypatch):
    monkeypatch.setattr(resume, 'sha', lambda _: 'changed')
    called = Mock()
    monkeypatch.setattr(resume.modulation_test, 'run', called)
    with pytest.raises(ValueError, match='registration changed'):
        resume.run('expected')
    called.assert_not_called()


def test_new_namespace_is_restored_when_frozen_runner_fails(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(resume, 'verify', lambda _: None)
    previous = resume.modulation_test.ROOT

    def interrupted(case):
        assert case == 'fine_time'
        assert resume.modulation_test.ROOT == Path('modulation-resume-v1')
        raise TimeoutError('fixture interruption; no TDGL')

    monkeypatch.setattr(resume.modulation_test, 'run', interrupted)
    with pytest.raises(TimeoutError):
        resume.run('expected')
    assert resume.modulation_test.ROOT == previous
    assert not (resume.ROOT/'pre-exit.json').exists()


def test_corrupt_archive_cannot_create_preexit_pass(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    resume.ROOT.mkdir()
    monkeypatch.setattr(resume, 'verify', lambda _: None)
    monkeypatch.setattr(resume.modulation_test, 'run', lambda _: None)
    monkeypatch.setattr(resume.pilot_cycle, 'load_fields', Mock(side_effect=ValueError('bad archive')))
    with pytest.raises(ValueError, match='bad archive'):
        resume.run('expected')
    assert not (resume.ROOT/'pre-exit.json').exists()


def reader_fixture(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    resume.ROOT.mkdir()
    (resume.ROOT/'cycle-fine_time').mkdir()
    (resume.ROOT/'cycle-fine_time/ledger.json').write_text(json.dumps({'status': 'complete', 'files': {}}))
    (resume.ROOT/'pre-exit.json').write_text(json.dumps(dict(
        passed=True, freeze_sha256='seal', identity=dict(boot_id='old', hostname='writer'),
        ledger_sha256='ledger')))
    Path('modulation-resume-deadline.json').write_text(json.dumps(dict(
        status='complete', child_exit_code=0, utc_elapsed_s=3400)))
    monkeypatch.setattr(resume, 'host_evidence', lambda text, guard: text)
    monkeypatch.setattr(resume, 'verify', lambda _: None)
    monkeypatch.setattr(resume, 'identity', lambda: dict(boot_id='new', hostname='reader'))
    monkeypatch.setattr(resume, 'sha', lambda _: 'ledger')
    fake = Mock(return_value=({'accepted': False, 'mean': None}, {}))
    monkeypatch.setattr(resume.audit_cycle_main, 'trace', fake)
    return fake, dict(eligible=True, elapsed_s=3410, observed_sleep=False, on_ac_power=True)


@pytest.mark.parametrize('reason', ['stale_ledger', 'same_vm', 'overdue', 'sleep', 'power'])
def test_reader_rejects_invalid_evidence_before_analysis(tmp_path, monkeypatch, reason):
    fake, host = reader_fixture(tmp_path, monkeypatch)
    if reason == 'stale_ledger':
        monkeypatch.setattr(resume, 'sha', lambda _: 'changed')
    elif reason == 'same_vm':
        monkeypatch.setattr(resume, 'identity', lambda: dict(boot_id='old', hostname='reader'))
    elif reason == 'overdue':
        Path('modulation-resume-deadline.json').write_text(json.dumps(dict(
            status='deadline_exceeded', child_exit_code=0, utc_elapsed_s=3501)))
    elif reason == 'sleep':
        host['observed_sleep'] = True
    else:
        host['on_ac_power'] = False
    with pytest.raises(ValueError):
        resume.read('seal', host)
    fake.assert_not_called()
    assert not (resume.ROOT/'independent.json').exists()


def test_independent_rejection_is_preserved_and_references_restored(tmp_path, monkeypatch):
    fake, host = reader_fixture(tmp_path, monkeypatch)
    prior = resume.audit_cycle_main.CASES
    resume.read('seal', host)
    fake.assert_called_once_with('fine_time', Path('registration.json'), Path('no-parent-cache'))
    assert resume.audit_cycle_main.CASES == prior
    report = json.loads((resume.ROOT/'independent.json').read_text())
    assert report['audit_passed'] and report['qualification']['accepted'] is False
    assert report['qualification']['mean'] is None and report['new_physics_solves'] == 0
    assert not report['optimization_qualified']


def test_ledger_mutation_during_audit_prevents_pass(tmp_path, monkeypatch):
    fake, host = reader_fixture(tmp_path, monkeypatch)

    def mutate(*_):
        monkeypatch.setattr(resume, 'sha', lambda _: 'mutated')
        return {'accepted': True, 'mean': .1}, {}

    fake.side_effect = mutate
    with pytest.raises(ValueError, match='changed during reader'):
        resume.read('seal', host)
    assert not (resume.ROOT/'independent.json').exists()
    with pytest.raises(FileExistsError):
        resume.read('seal', host)
    assert fake.call_count == 1


def test_retained_failed_reader_marker_prevents_overwrite(tmp_path, monkeypatch):
    fake, host = reader_fixture(tmp_path, monkeypatch)
    (resume.ROOT/'reader-started.json').write_text('retained prior failed attempt')
    with pytest.raises(FileExistsError):
        resume.read('seal', host)
    fake.assert_not_called()
    assert (resume.ROOT/'reader-started.json').read_text() == 'retained prior failed attempt'


@pytest.mark.parametrize('times,ac,valid', [
    ([90,120,150], True, True),
    ([90,151], True, False),
    ([90,90,150], True, False),
    ([110,140,150], True, False),
    ([90,120], True, False),
    ([90,120,150], False, True),
])
def test_host_eligibility_is_derived_from_native_boundaries_and_gaps(times, ac, valid):
    power = 'AC Power' if ac else 'Battery Power'
    text = ''.join(f"OBS {t}\nNow drawing from '{power}'\n battery details\n" for t in times)
    result = resume.host_evidence(text, dict(started_unix=100, finished_unix=145))
    assert result['eligible'] is valid
    assert result['on_ac_power'] is ac
    assert result['native_observations'] == text


def test_incomplete_power_observations_are_rejected():
    with pytest.raises(ValueError, match='Incomplete'):
        resume.host_evidence("OBS 90\nOBS 120\nNow drawing from 'AC Power'", {})
