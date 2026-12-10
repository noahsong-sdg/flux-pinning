import json
from pathlib import Path

import h5py
import numpy as np
import pytest

from flux_pinning.shared_storage import create_shared, pack_point, verify, compare, sha, INDEX, SHARED


def fixture(tmp_path):
    device = tmp_path/'device.h5'
    with h5py.File(device, 'x') as file:
        file.attrs['name'] = 'test device'
        file['mesh/sites'] = np.arange(6.).reshape(3, 2)
        file['opaque'] = np.void(b'never unpickle')
    source = tmp_path/'source.h5'
    with h5py.File(source, 'x') as file, h5py.File(device) as base:
        base.copy('/', file.create_group('solution'), name='device')
        file['solution'].attrs['current'] = 1.
        file['data/0/psi'] = np.array([1+2j, 3-4j])
        file['data/0/running_state/dt'] = np.array([.1, .2, 0., 0.])
        file['data/0/running_state/mu'] = np.array([[1., 2., 0., 0.], [3., 4., 0., 0.]])
        file['data/0/running_state/theta'] = np.zeros((2, 4))
        file['data/0'].attrs['time'] = .3
    root = tmp_path/'bundle'
    root.mkdir()
    create_shared(device, root)
    return source, root


def test_old_padded_file_roundtrip_and_single_shared_device(tmp_path):
    source, root = fixture(tmp_path)
    for i in range(2):
        target = root/f'point-{i:02d}.h5'
        pack_point(source, target)
        with h5py.File(source) as before, h5py.File(target) as after:
            compare(before, after)
            assert isinstance(after['solution'].get('device', getlink=True), h5py.ExternalLink)
            assert after['data/0/running_state/dt'].shape == (2,)
    assert len(verify(root)['files']) == 3


@pytest.mark.parametrize('failure', ['missing_shared', 'changed_shared', 'changed_point', 'stale_index'])
def test_missing_corrupt_and_stale_bundle_rejected(tmp_path, failure):
    source, root = fixture(tmp_path)
    target = root/'point-00.h5'
    pack_point(source, target)
    if failure == 'missing_shared':
        (root/SHARED).rename(root/'held.h5')
    if failure == 'changed_shared':
        with h5py.File(root/SHARED, 'r+') as file: file['device/mesh/sites'][0, 0] += 1
    if failure == 'changed_point':
        with h5py.File(target, 'r+') as file: file['data/0/psi'][0] += 1
    if failure == 'stale_index':
        value = json.loads((root/INDEX).read_text())
        del value['files'][target.name]
        (root/INDEX).write_text(json.dumps(value))
    with pytest.raises(ValueError): verify(root)


def test_different_device_fails_before_new_point_written(tmp_path):
    source, root = fixture(tmp_path)
    with h5py.File(source, 'r+') as file:
        file['solution/device/mesh/sites'][0, 0] += 1
    with pytest.raises(ValueError, match='Dataset differs'):
        pack_point(source, root/'point-00.h5')
    assert not (root/'point-00.h5').exists()


def test_unregistered_external_link_rejected_even_with_updated_hash(tmp_path):
    source, root = fixture(tmp_path)
    target = root/'point-00.h5'
    pack_point(source, target)
    with h5py.File(target, 'r+') as file:
        file['bad'] = h5py.ExternalLink(SHARED, '/device')
    value = json.loads((root/INDEX).read_text())
    value['files'][target.name] = sha(target)
    (root/INDEX).write_text(json.dumps(value))
    with pytest.raises(ValueError, match='Unregistered external'):
        verify(root)


def test_nonzero_discarded_padding_rejected_without_success_manifest(tmp_path):
    source, root = fixture(tmp_path)
    with h5py.File(source, 'r+') as file:
        file['data/0/running_state/mu'][0, 3] = 1.
    with pytest.raises(ValueError, match='nonzero padding'):
        pack_point(source, root/'point-00.h5')
    assert set(json.loads((root/INDEX).read_text())['files']) == {SHARED}


@pytest.mark.parametrize('failure', ['missing_device', 'hard_link_cycle'])
def test_invalid_link_structure_rejected_even_with_updated_hash(tmp_path, failure):
    source, root = fixture(tmp_path)
    target = root/'point-00.h5'
    pack_point(source, target)
    with h5py.File(target, 'r+') as file:
        if failure == 'missing_device':
            del file['solution/device']
        else:
            file['solution/cycle'] = file['solution']
    value = json.loads((root/INDEX).read_text())
    value['files'][target.name] = sha(target)
    (root/INDEX).write_text(json.dumps(value))
    with pytest.raises(ValueError, match='exactly one|Cyclic hard links'):
        verify(root)
