from pathlib import Path
import json
import sys
from unittest.mock import Mock

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import finish_modulation as final


def recording(root, monkeypatch):
    root.mkdir()
    np.savez_compressed(root/'raw.npz', time=np.arange(1, 1102)*.005,
                        voltage_V0=np.full(1101, .25))
    np.savez(root/'geometry.npz', fixture=np.ones(1))
    values = dict(density=np.ones(1), field=np.ones((1, 2)), voltage=np.array([.25]))
    monkeypatch.setattr(final.pilot_cycle, 'Projection', lambda **_: lambda data: values)
    with h5py.File(root/'fields.h5', 'w') as file:
        for index, step in enumerate((0, 500, 1000, 1100)):
            group = file.create_group(f'data/{index}')
            full = step in (0, 1100)
            group.attrs.update(compact_schema='cycle-v1', full_fields=full,
                               step=step, time=0 if step == 0 else (step+.5)*.005)
            for name, value in values.items():
                group['cycle_'+name] = value
            if full:
                for name in ('psi', 'mu', 'normal_current'):
                    group[name] = np.ones(1)
    refresh_ledger(root)


def refresh_ledger(root):
    final.write(root/'ledger.json', dict(status='complete', files={
        name: dict(sha256=final.sha(root/name)) for name in ('raw.npz', 'geometry.npz', 'fields.h5')}))


def test_pairing_cache_preserves_exact_results_and_loads_each_member_once(tmp_path, monkeypatch):
    root = tmp_path/'trace'
    recording(root, monkeypatch)
    with np.load(root/'raw.npz') as raw:
        cls = type(raw)
    original = cls.__getitem__
    counts = []

    def counted(raw, key):
        if str(raw.zip.filename).endswith('raw.npz'):
            counts.append(key)
        return original(raw, key)

    monkeypatch.setattr(cls, '__getitem__', counted)
    old = final.pilot_cycle.load_fields(root)
    assert counts.count('time') == counts.count('voltage_V0') == 3
    old[0].close()
    counts.clear()
    before = final.pilot_cycle.frame_time
    new = final.checked_fields(root, None)
    assert counts.count('time') == counts.count('voltage_V0') == 1
    assert isinstance(new[0], cls) and set(new[0].files) == {'time', 'voltage_V0'}
    assert final.pilot_cycle.frame_time is before
    for index in (1, 2):
        assert np.array_equal(old[index], new[index])
    for name in old[3]:
        assert np.array_equal(old[3][name], new[3][name])
    new[0].close()


def test_cache_preserves_pairing_mismatch_and_restores_function(tmp_path, monkeypatch):
    root = tmp_path/'trace'
    recording(root, monkeypatch)
    with h5py.File(root/'fields.h5', 'r+') as file:
        file['data/1/cycle_voltage'][0] = .5
    refresh_ledger(root)
    before = final.pilot_cycle.frame_time
    with pytest.raises(ValueError, match='Spatial/voltage mismatch'):
        final.checked_fields(root, None)
    assert final.pilot_cycle.frame_time is before


def test_stale_record_is_still_rejected(tmp_path, monkeypatch):
    root = tmp_path/'trace'
    recording(root, monkeypatch)
    (root/'raw.npz').write_bytes(b'stale or replaced data')
    with pytest.raises(ValueError, match='Changed saved result'):
        final.checked_fields(root, None)


def test_wrong_execution_seal_blocks_physics(monkeypatch):
    monkeypatch.setattr(final, 'sha', lambda _: 'changed')
    solve = Mock()
    monkeypatch.setattr(final.modulation_test, 'run', solve)
    with pytest.raises(ValueError, match='Changed final execution'):
        final.run('expected')
    solve.assert_not_called()


def test_remaining_arm_restores_root_on_error_and_never_retries(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(final, 'verify', lambda _: None)
    previous = final.modulation_test.ROOT
    calls = []

    def interrupted(case):
        calls.append(case)
        assert final.modulation_test.ROOT == final.ROOT
        raise TimeoutError('synthetic interruption; no TDGL')

    monkeypatch.setattr(final.modulation_test, 'run', interrupted)
    with pytest.raises(TimeoutError):
        final.run('seal')
    assert calls == ['intermediate'] and final.modulation_test.ROOT == previous
    assert not (final.EVIDENCE/'pre-exit.json').exists()
    with pytest.raises(FileExistsError):
        final.run('seal')
    assert calls == ['intermediate']


def reader_fixture(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    final.EVIDENCE.mkdir()
    root = final.ROOT/'cycle-intermediate'
    root.mkdir(parents=True)
    final.write(root/'ledger.json', dict(status='complete', files={}))
    final.write(final.EVIDENCE/'pre-exit.json', dict(passed=True, freeze_sha256='seal',
        identity=dict(boot_id='writer', hostname='writer'), ledger_sha256='ledger'))
    final.write(Path('modulation-final-deadline.json'), dict(status='complete',
        child_exit_code=0, utc_elapsed_s=3000))
    monkeypatch.setattr(final, 'verify', lambda _: None)
    monkeypatch.setattr(final, 'sha', lambda _: 'ledger')
    monkeypatch.setattr(final.previous, 'identity', lambda: dict(boot_id='reader', hostname='reader'))
    host = dict(eligible=True, elapsed_s=3010, observed_sleep=False, on_ac_power=True)
    monkeypatch.setattr(final.previous, 'host_evidence', lambda *_: host)
    trace = Mock(return_value=(dict(accepted=False, mean=None), {}))
    monkeypatch.setattr(final.audit_cycle_main, 'trace', trace)
    return trace, host


@pytest.mark.parametrize('reason', ['same_vm', 'stale_ledger', 'overdue', 'power', 'old_reader'])
def test_reader_cannot_score_invalid_evidence(tmp_path, monkeypatch, reason):
    trace, host = reader_fixture(tmp_path, monkeypatch)
    if reason == 'same_vm':
        monkeypatch.setattr(final.previous, 'identity', lambda: dict(boot_id='writer', hostname='reader'))
    elif reason == 'stale_ledger':
        monkeypatch.setattr(final, 'sha', lambda _: 'stale')
    elif reason == 'overdue':
        final.write(Path('modulation-final-deadline.json'), dict(status='deadline_exceeded',
            child_exit_code=0, utc_elapsed_s=3501))
    elif reason == 'power':
        host['on_ac_power'] = False
    else:
        (final.EVIDENCE/'reader-started.json').write_text('prior failed reader')
    with pytest.raises((ValueError, FileExistsError)):
        final.read('seal', 'native observations')
    trace.assert_not_called()
    assert not (final.EVIDENCE/'independent.json').exists()


def test_rejection_preserved_and_ledger_mutation_fails(tmp_path, monkeypatch):
    trace, _ = reader_fixture(tmp_path, monkeypatch)
    final.read('seal', 'native observations')
    report = json.loads((final.EVIDENCE/'independent.json').read_text())
    assert report['audit_passed'] and report['qualification']['mean'] is None
    assert not report['qualification']['accepted'] and not report['optimization_qualified']
    trace.assert_called_once_with('intermediate', Path('registration.json'), Path('no-parent-cache'))


def test_reader_refuses_changed_ledger_after_analysis(tmp_path, monkeypatch):
    trace, _ = reader_fixture(tmp_path, monkeypatch)

    def mutate(*_):
        monkeypatch.setattr(final, 'sha', lambda _: 'mutated')
        return dict(accepted=True, mean=.02), {}

    trace.side_effect = mutate
    with pytest.raises(ValueError, match='changed during first reader'):
        final.read('seal', 'native observations')
    assert not (final.EVIDENCE/'independent.json').exists()


def test_preexit_ledger_mutation_prevents_pass(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(final, 'verify', lambda _: None)
    monkeypatch.setattr(final.modulation_test, 'run', lambda _: None)
    root = final.ROOT/'cycle-intermediate'
    root.mkdir(parents=True)
    final.write(root/'ledger.json', dict(status='complete', files={}))

    def mutate(*_):
        final.write(root/'ledger.json', dict(status='changed', files={}))
        return Mock(), np.zeros(1), np.zeros(1, dtype=int), {}

    monkeypatch.setattr(final, 'checked_fields', mutate)
    with pytest.raises(ValueError, match='changed during pre-exit'):
        final.run('seal')
    assert not (final.EVIDENCE/'pre-exit.json').exists()


def test_analysis_aliases_preserve_originals_and_refuse_stale_workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for path in (final.ROOT, final.EVIDENCE, Path('modulation-run')):
        path.mkdir()
    final.write(final.ROOT/'host-evidence.json', dict(arm='fine_time', eligible=True))
    final.write(final.EVIDENCE/'host-evidence.json', dict(arm='intermediate', eligible=True))
    original = Path('modulation-run/failed.json')
    original.write_text('preserved old failure')
    Path('modulation-resume-deadline.json').write_text('actual fine-time guard')
    Path('modulation-final-deadline.json').write_text('actual intermediate guard')
    monkeypatch.setattr(final.pilot_cycle, 'check_freeze', lambda _: dict(files={'tests/old.py': 'hash'}))
    root = Path('closeout')
    final.analysis_workspace(root)
    assert (root/'modulation-run').resolve() == final.ROOT.resolve()
    assert (root/'modulation-fine_time-deadline.json').read_text() == 'actual fine-time guard'
    assert (root/'modulation-intermediate-deadline.json').read_text() == 'actual intermediate guard'
    host = json.loads((root/'modulation-host-evidence.json').read_text())
    assert host == {name: dict(arm=name, eligible=True) for name in ('fine_time', 'intermediate')}
    assert original.read_text() == 'preserved old failure'
    with pytest.raises(FileExistsError):
        final.analysis_workspace(root)
