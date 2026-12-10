"""Known partial records: check integrity without manufacturing valid scores."""
from pathlib import Path
import sys

import h5py
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from audit_mesh_retry import partial,replay_prefix


def make_partial(root):
    sites = np.array([[-16.,-8.],[16.,-8.],[16.,8.],[-16.,8.]])
    triangles = np.array([[0,1,2],[0,2,3]])
    edges = np.array([[0,1],[1,2],[2,3],[0,3]])
    lengths = np.linalg.norm(sites[edges[:,1]]-sites[edges[:,0]],axis=1)
    probes = np.array([0,2])
    mu = 2*sites[:,0]+3*sites[:,1]
    np.savez(root/'geometry.npz',sites=sites,triangles=triangles,edges=edges,
             lengths=lengths,probes=probes)
    with h5py.File(root/'fields.h5','w') as file:
        for index,step in enumerate((0,500,1000)):
            group = file.create_group(f'data/{index}')
            full = index in (0,2)
            group.attrs.update(compact_schema='cycle-v1',full_fields=full,
                               step=step,time=step*.01,timestamp='2026-11-07T02:00:00')
            group['cycle_density'] = np.ones(1225)
            group['cycle_field'] = np.tile([-2.,-3.],(1225,1))
            group['cycle_voltage'] = [mu[0]-mu[2]]
            if full:
                group['psi'] = np.ones(4,complex)
                group['mu'] = mu
                group['normal_current'] = -np.diff(mu[edges],axis=1).ravel()/lengths
                group['supercurrent'] = np.zeros(4)
                group['induced_vector_potential'] = np.zeros((4,2))
            if step:
                running = group.create_group('running_state')
                running['dt'] = np.full(500,.01)
                running['mu'] = np.tile(mu[probes,None],(1,500))
                running['theta'] = np.zeros((2,500))


def test_correct_partial_is_audited_without_a_score(tmp_path):
    make_partial(tmp_path)
    result = partial(tmp_path)
    assert not result['accepted'] and result['mean'] is None
    assert not result['score_available'] and result['final_full_fields']
    assert result['raw_saved_steps'] == 1000
    assert result['maximum_projection_error'] <= 1e-12


@pytest.mark.parametrize('corruption',['old_compact_final','wrong_probe_voltage','stale_raw'])
def test_invalid_or_stale_partial_is_rejected(tmp_path,corruption):
    make_partial(tmp_path)
    if corruption == 'stale_raw':
        (tmp_path/'raw.npz').write_bytes(b'old completed export')
    else:
        with h5py.File(tmp_path/'fields.h5','r+') as file:
            if corruption == 'old_compact_final':
                group = file['data/2']
                group.attrs['full_fields'] = False
                for name in ('psi','mu','normal_current','supercurrent','induced_vector_potential'):
                    del group[name]
            else:
                file['data/1/cycle_voltage'][0] += 1
    with pytest.raises(AssertionError):
        partial(tmp_path)


def test_prefix_replay_is_a_descriptive_integrity_check(tmp_path):
    old,new = tmp_path/'old',tmp_path/'new'
    old.mkdir()
    new.mkdir()
    make_partial(old)
    make_partial(new)
    result = replay_prefix(old,new)
    assert result['descriptive_only'] and not result['requires_investigation']
    assert result['compared_regular_frames'] == 3 and result['last_step'] == 1000
    with h5py.File(new/'fields.h5','r+') as file:
        file['data/1/running_state/mu'][0,0] += 1
    result = replay_prefix(old,new)
    assert result['requires_investigation'] and not result['running_buffers_bitwise']
