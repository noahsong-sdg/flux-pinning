import importlib.util
from pathlib import Path
import sys

import h5py
import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
spec = importlib.util.spec_from_file_location('payload',
    'benchmarks/paper-reproduction/archive_durability_payload.py')
payload = importlib.util.module_from_spec(spec)
spec.loader.exec_module(payload)


def test_payload_roundtrip_and_early_damage(tmp_path):
    path = tmp_path/'payload.h5'
    report = payload.exercise(path, 12, True)
    assert report['identifiers_invalidated'] == [True, True, True]
    assert report['fsync'] is False
    payload.exercise(path, 12, False)
    with h5py.File(path, 'r+') as file:
        assert file['data/6/running_state/mu'].shape == (2, 256)
        assert file['data/6/cycle_density'].shape == (288,)
        file['data/6/running_state/mu'][0, -1] = -999
    with pytest.raises(AssertionError):
        payload.exercise(path, 12, False)


def test_stale_input_refuses_before_read(tmp_path):
    path = tmp_path/'seal.json'
    path.write_text('{"files": {"'+str(path)+'": "stale"}}')
    with pytest.raises(RuntimeError, match='Frozen input changed'):
        payload.verify_freeze(path)
