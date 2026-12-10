import importlib.util
from pathlib import Path

import h5py
import pytest

SOURCE = Path('benchmarks/paper-reproduction/archive_durability.py')
spec = importlib.util.spec_from_file_location('archive_durability', SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@pytest.mark.parametrize('sync', [False, True])
def test_closed_known_truth_archive(tmp_path, sync):
    path = tmp_path/'fixture.h5'
    report = module.make(path, 12, sync)
    assert report['groups'] == 12
    assert all(report['identifiers_invalidated'])
    assert report['sha256'] == module.sha(path)


def test_early_group_damage_is_detected(tmp_path):
    path = tmp_path/'fixture.h5'
    module.make(path, 12, False)
    with h5py.File(path, 'r+') as file:
        file['data/6/cycle_density'][0] = -999
    with pytest.raises(AssertionError):
        module.check(path, 12)
