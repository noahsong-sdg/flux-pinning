"""Regression for contact provenance beyond readable/finite HDF5 arrays."""
import importlib.util
from pathlib import Path

import h5py
import pytest

spec = importlib.util.spec_from_file_location('contact_audit', Path(__file__).parents[1]/'benchmarks/edge-bulk-pilot/verify_contacts.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def device(file):
    group = file.create_group('device')
    group.attrs['length_units'] = 'um'
    group.create_dataset('film/points', data=[[0., 0.], [8., 16.]])
    group.create_dataset('terminals/source/points', data=[[0., 7.92], [8., 8.08]])
    group['terminals/source'].attrs['name'] = 'source'
    group.create_group('layer').attrs['thickness'] = .05
    group.create_dataset('probe_points', data=[[0., 6.4], [0., -6.4]])
    return group


@pytest.mark.parametrize('corrupt', ['polygon', 'attribute', 'missing', 'dtype'])
def test_finite_but_changed_contact_tree_is_rejected(tmp_path, corrupt):
    with h5py.File(tmp_path/'old.h5', 'w') as a, h5py.File(tmp_path/'new.h5', 'w') as b:
        old, new = device(a), device(b)
        assert len(audit.compare_groups(old, new)) == 3
        if corrupt == 'polygon': new['terminals/source/points'][0, 1] += .01
        elif corrupt == 'attribute': new['terminals/source'].attrs['name'] = 'drain'
        elif corrupt == 'missing': del new['terminals/source/points']
        else:
            del new['terminals/source/points']
            new.create_dataset('terminals/source/points', data=[[0, 8], [8, 8]], dtype='i8')
        with pytest.raises(AssertionError): audit.compare_groups(old, new)
