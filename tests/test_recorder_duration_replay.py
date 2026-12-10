import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
from recorder_duration_replay import SaveTiming, timing_check, frozen


def test_actual_pacing_without_real_sleep():
    now = [0.]
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        now[0] += seconds

    pacing = SaveTiming(count=3, duration=1., clock=lambda: now[0], sleep=sleep)
    for i in range(3):
        assert pacing.save(lambda handler: i, None) == i
    assert timing_check(pacing.events, count=3, duration=1.)['actual_start_span_s'] == 1.
    assert max(sleeps) <= .25
    with pytest.raises(RuntimeError, match='More saves'):
        pacing.save(lambda handler: None, None)


def test_failed_save_keeps_partial_timing():
    pacing = SaveTiming(count=3, duration=1.)

    def failure(handler):
        raise OSError('synthetic failure')

    with pytest.raises(OSError):
        pacing.save(failure, None)
    assert pacing.events[0]['end_s'] is None
    with pytest.raises(RuntimeError, match='Incomplete'):
        timing_check(pacing.events, count=3, duration=1.)


def test_idle_then_burst_is_not_distributed_recording():
    events = [dict(index=i, start_s=600., end_s=600.) for i in range(3)]
    with pytest.raises(RuntimeError, match='span'):
        timing_check(events, count=3, duration=600.)
    events = [dict(index=i, start_s=t, end_s=t) for i, t in enumerate([0., .1, 600.])]
    with pytest.raises(RuntimeError, match='cadence'):
        timing_check(events, count=3, duration=600.)


def test_stale_freeze_refuses_before_output(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('old').write_text('changed')
    Path('recorder-duration-replay-freeze.json').write_text('{"files":{"old":"stale"}}')
    with pytest.raises(RuntimeError, match='Frozen input changed'):
        frozen()
    assert not Path('recorder-duration-replay-v1').exists()
