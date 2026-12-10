"""Cancellation must preserve saved arrays, never synthesize a complete trace."""
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import sys

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from compact_cycle_v2 import compact_recording
from tdgl.solver.runner import DataHandler, Runner


def fixture():
    sites = np.array([[-16.,-8.],[16.,-8.],[16.,8.],[-16.,8.]])
    triangles = np.array([[0,1,2],[0,2,3]])
    edges = np.array([[0,1],[1,2],[2,3],[0,3]])
    lengths = np.linalg.norm(sites[edges[:,1]]-sites[edges[:,0]], axis=1)
    device = SimpleNamespace(mesh=SimpleNamespace(sites=sites, elements=triangles,
        edge_mesh=SimpleNamespace(edges=edges, edge_lengths=lengths)),
        probe_point_indices=np.array([0,2]))
    mu = sites[:,0]*2 + sites[:,1]*3
    data = dict(psi=np.ones(4,complex), mu=mu,
                normal_current=-np.diff(mu[edges],axis=1).ravel()/lengths,
                supercurrent=np.ones(4), induced_vector_potential=np.zeros((4,2)))
    return device, data


@pytest.mark.parametrize('step', [500, 507])
@pytest.mark.parametrize('error', [None, KeyboardInterrupt, TimeoutError])
def test_last_saved_frame_survives_close_and_array_mutation(tmp_path, step, error):
    device, data = fixture()
    expected = {k:v.copy() for k,v in data.items()}
    path = tmp_path/'fields.h5'
    old_save, old_run = DataHandler.save_time_step, Runner.run
    def fake_run(runner):
        handler = runner.data_handler
        handler.save_time_step(dict(step=step,time=3.,dt=.01), data,
                               {'dt':np.array([.01,.02])})
        for value in data.values():
            value[:] = 99
        if error is not None:
            raise error('cancelled fixture')
    from unittest.mock import patch
    catching = nullcontext() if error is None else pytest.raises(error)
    with catching, patch.object(Runner,'run',fake_run):
        with compact_recording(device, 12048):
            with DataHandler(str(path)) as handler:
                Runner.run(SimpleNamespace(data_handler=handler))
    assert DataHandler.save_time_step is old_save and Runner.run is old_run
    with h5py.File(path) as file:
        group = file['data/0']
        assert group.attrs['full_fields'] and group.attrs['step'] == step
        assert group.attrs['time'] == 3.
        for key, value in expected.items():
            assert np.array_equal(group[key][:], value)
        assert np.array_equal(group['running_state/dt'][:], [.01,.02])


def test_only_terminal_compact_frame_is_promoted(tmp_path):
    device, data = fixture()
    def fake_run(runner):
        for step in (0,500,1000):
            runner.data_handler.save_time_step(dict(step=step,time=step*.01,dt=.01), data, None)
    from unittest.mock import patch
    with patch.object(Runner,'run',fake_run), compact_recording(device, 12048):
        with DataHandler(str(tmp_path/'fields.h5')) as handler:
            Runner.run(SimpleNamespace(data_handler=handler))
    with h5py.File(tmp_path/'fields.h5') as file:
        assert ['psi' in file[f'data/{i}'] for i in range(3)] == [True,False,True]
