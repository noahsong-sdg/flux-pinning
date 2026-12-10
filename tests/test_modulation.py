from pathlib import Path
import json
import sys
from unittest.mock import Mock

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import modulation_test as runner
from analyze_modulation import block_summary,differences,eligible


@pytest.mark.parametrize('fails',[False,True])
def test_frozen_runner_substitutions_restore_even_after_failure(tmp_path,monkeypatch,fails):
    monkeypatch.chdir(tmp_path)
    manifest=dict(experiment='bounded_modulation_sensitivity',cases={k:list(v) for k,v in runner.CASES.items()})
    monkeypatch.setattr(runner.pilot_cycle,'check_freeze',lambda _:manifest)
    root=tmp_path/'modulation-run';root.mkdir()
    monkeypatch.setattr(runner,'workspace',lambda *_:None)
    before=(runner.pilot_cycle.CASES,runner.pilot_cycle.compact_recording)
    def fake_run(case,out,freeze):
        assert Path.cwd()==root and case=='fine_time' and out==Path('cycle-fine_time')
        assert runner.pilot_cycle.CASES=={'fine_time':(.35,.0075),'intermediate':(.4,.0075)}
        assert runner.pilot_cycle.compact_recording is runner.compact_recording
        if fails:raise RuntimeError('fixture; not a physics solve')
    monkeypatch.setattr(runner.pilot_cycle,'run',fake_run)
    if fails:
        with pytest.raises(RuntimeError):runner.run('fine_time')
    else:runner.run('fine_time')
    assert Path.cwd()==tmp_path
    assert (runner.pilot_cycle.CASES,runner.pilot_cycle.compact_recording)==before


def test_wrong_or_stale_registration_prevents_execution(tmp_path,monkeypatch):
    monkeypatch.chdir(tmp_path)
    fake=Mock();monkeypatch.setattr(runner.pilot_cycle,'run',fake)
    monkeypatch.setattr(runner.pilot_cycle,'check_freeze',lambda _:dict(experiment='old',cases={}))
    with pytest.raises(ValueError,match='Wrong registered'):runner.run('fine_time')
    fake.assert_not_called()
    monkeypatch.setattr(runner.pilot_cycle,'check_freeze',lambda _:dict(
        experiment='bounded_modulation_sensitivity',cases={k:list(v) for k,v in runner.CASES.items()}))
    with pytest.raises(ValueError,match='First registered'):runner.run('intermediate')
    fake.assert_not_called()


def test_descriptors_do_not_hide_pointwise_or_mean_pattern_changes():
    t=np.arange(0,12001,5.)
    a={'field':np.c_[np.sin(2*np.pi*t/600),np.cos(2*np.pi*t/600)]}
    b={'field':-a['field']+np.array([.2,-.1])}
    result=differences(a,b)
    for row in result.values():
        assert row['field']['pointwise_rms']>1
        assert row['field']['mean_pattern_rms']==pytest.approx(np.sqrt(.025))
    bins=np.ones(12000)*.123
    summary=block_summary(a,bins)
    assert all(row['voltage_mean']==pytest.approx(.123) for row in summary.values())
    assert all(len(row['mean_vectors']['field'])==2 for row in summary.values())


def test_stale_or_overdue_completion_is_ineligible_even_with_raw_output(tmp_path):
    (tmp_path/'raw.npz').write_bytes(b'pre-existing output is not qualification')
    ledger={'status':'complete'}
    guard={'status':'complete','child_exit_code':0,'utc_elapsed_s':3400}
    host={'eligible':True,'elapsed_s':3410,'observed_sleep':False,'on_ac_power':True}
    assert eligible(ledger,guard,host)
    assert not eligible({'status':'failed'},guard,host)
    for change in ({'status':'deadline_exceeded'},{'child_exit_code':3},{'utc_elapsed_s':3500}):
        assert not eligible(ledger,{**guard,**change},host)
    for change in ({'eligible':False},{'elapsed_s':3600},{'observed_sleep':True},{'on_ac_power':False}):
        assert not eligible(ledger,guard,{**host,**change})
