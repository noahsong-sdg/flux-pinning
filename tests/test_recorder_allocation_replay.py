import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import recorder_allocation_replay as replay
from compact_cycle import compact_recording as old_recording
from compact_cycle_v2 import compact_recording
from tdgl.solver.runner import DataHandler, Runner


def device():
    sites = np.array([[-16., -8.], [16., -8.], [16., 8.], [-16., 8.]])
    edges = np.array([[0, 1], [1, 2], [2, 3], [0, 3]])
    return SimpleNamespace(mesh=SimpleNamespace(sites=sites,
        elements=np.array([[0, 1, 2], [0, 2, 3]]), edge_mesh=SimpleNamespace(
            edges=edges, edge_lengths=np.linalg.norm(np.diff(sites[edges], axis=1)[:, 0], axis=1))),
        probe_point_indices=np.array([0, 2]))


@pytest.mark.parametrize('recorder', [compact_recording, old_recording])
def test_promotion_and_missing_finalizer_control(tmp_path, recorder):
    d = device()
    path = tmp_path/'fields.h5'
    before = DataHandler.save_time_step, Runner.run
    with patch.object(Runner, 'run', lambda r: replay.emit(r, d, 3)):
        with recorder(d, replay.END), DataHandler(str(path)) as handler:
            Runner.run(SimpleNamespace(data_handler=handler))
    assert (DataHandler.save_time_step, Runner.run) == before
    with h5py.File(path, 'r') as file:
        if recorder is old_recording:
            with pytest.raises(AssertionError):
                replay.check_frames(file, d, 3)
        else:
            replay.check_frames(file, d, 3)
    if recorder is compact_recording:
        with h5py.File(path, 'r+') as file:
            file['data/1/cycle_density'][0] = -999
        with h5py.File(path, 'r') as file, pytest.raises(AssertionError):
            replay.check_frames(file, d, 3)


def test_stale_freeze_refuses_before_any_file_write(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('old').write_text('changed')
    Path('recorder-allocation-replay-freeze.json').write_text('{"files":{"old":"stale"}}')
    with pytest.raises(RuntimeError, match='Frozen input changed'):
        replay.frozen()
    assert not replay.ROOT.exists()


def test_disk_guards_include_temporary_file(tmp_path, monkeypatch):
    monkeypatch.setattr(replay.shutil, 'disk_usage', lambda _: SimpleNamespace(free=0))
    with pytest.raises(RuntimeError, match='reserve'):
        replay.budget(tmp_path)
    monkeypatch.setattr(replay.shutil, 'disk_usage', lambda _: SimpleNamespace(free=1024**3))
    monkeypatch.setattr(replay, 'TOTAL_CAP', 16)
    (tmp_path/'fields.h5').write_bytes(b'12345678')
    (tmp_path/'fields.h5.tmp').write_bytes(b'123456789')
    with pytest.raises(RuntimeError, match='aggregate'):
        replay.budget(tmp_path)
