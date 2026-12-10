import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import production_recorder_replay as replay
from compact_cycle import retain_full


def test_production_schedule_and_promoted_final_frame():
    c = replay.settings()
    assert replay.scale(c['frames'])==dict(final_step=1964295,full_frames=21,datasets=23684)
    rows = [replay.base.state(i,c['frames']) for i in range(c['frames'])]
    full = [r for r in rows if retain_full(r['step'],r['time'],replay.base.END,100000)]
    assert len(full)==20 and len(full)+1==c['full_frames']
    assert rows[-1]['time']==9821.475 and rows[-1]['time']<replay.base.END
    assert not retain_full(rows[-1]['step'],rows[-1]['time'],replay.base.END,100000)
    assert len(replay.base.running(c['frames']-1,c['frames'])['dt'])==295
    assert replay.scale(1025)['full_frames']==7


@pytest.mark.parametrize('field,value',[('frames',1025),('final_step',1964294),
    ('full_frames',20),('file_cap_bytes',1024**3),('synthetic_dt',.01),('paced',True)])
def test_mismatched_registration_refused(tmp_path,monkeypatch,field,value):
    c = json.loads(replay.CONFIG.read_text())
    c[field] = value
    path = tmp_path/'config.json'
    path.write_text(json.dumps(c))
    monkeypatch.setattr(replay,'CONFIG',path)
    with pytest.raises(ValueError):
        replay.settings()


def test_disk_guard_includes_monitor_file(tmp_path,monkeypatch):
    c = replay.settings()
    monkeypatch.setattr(replay.shutil,'disk_usage',lambda _:SimpleNamespace(free=0))
    with pytest.raises(RuntimeError,match='reserve'):
        replay.budget(tmp_path,c)
    monkeypatch.setattr(replay.shutil,'disk_usage',lambda _:SimpleNamespace(free=1024**3))
    (tmp_path/'fields.h5').write_bytes(b'0'*8)
    (tmp_path/'fields.h5.tmp').write_bytes(b'1'*9)
    with pytest.raises(RuntimeError,match='aggregate'):
        replay.budget(tmp_path,dict(c,aggregate_h5_cap_bytes=16))
