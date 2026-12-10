import h5py
import numpy as np
import pytest

from flux_pinning.compact_storage import compact_recorder, valid_running_state


def buffers(count, capacity=8):
    dt = np.zeros((1, capacity))
    dt[:, :count] = .05
    mu = np.zeros((2, capacity))
    mu[:, :count] = np.arange(2*count).reshape(2, count)
    return dict(dt=dt, mu=mu, theta=mu.copy())


@pytest.mark.parametrize('count', [0, 1, 3, 8])
def test_stale_padded_buffers_trimmed_without_mutation(count):
    values = buffers(count)
    before = {key: value.copy() for key, value in values.items()}
    compact = valid_running_state(values)
    assert compact['dt'].shape == (count,)
    assert compact['mu'].shape == compact['theta'].shape == (2, count)
    for key, value in values.items():
        np.testing.assert_array_equal(value, before[key])
        assert not np.shares_memory(compact[key], value)


@pytest.mark.parametrize('fault', ['negative', 'nan', 'interior', 'mu_padding', 'theta_padding', 'shape'])
def test_invalid_data_is_not_silently_discarded(fault):
    values = buffers(3)
    if fault == 'negative': values['dt'][0, 4] = -.1
    if fault == 'nan': values['dt'][0, 1] = np.nan
    if fault == 'interior': values['dt'][0, 1] = 0
    if fault == 'mu_padding': values['mu'][0, 4] = 1
    if fault == 'theta_padding': values['theta'][1, 7] = 1
    if fault == 'shape': values['theta'] = np.zeros((2, 7))
    with pytest.raises(ValueError):
        valid_running_state(values)


@pytest.mark.parametrize('count', [0, 1, 3])
def test_production_handler_without_tdgl(count, tmp_path, monkeypatch):
    import tdgl
    import tdgl.solver.solver as solver
    monkeypatch.setattr(tdgl, 'solve', lambda *a, **kw: pytest.fail('No TDGL permitted'))
    original = solver.DataHandler
    values = buffers(count)
    before = {key: value.copy() for key, value in values.items()}
    target = tmp_path/'compact.h5'
    fields = dict(psi=np.array([1+2j, 3-4j]), mu=np.array([2., 3.]))
    with compact_recorder():
        assert solver.DataHandler is not original
        with solver.DataHandler(str(target)) as writer:
            writer.save_time_step(dict(step=0, time=0., dt=.01), fields, None)
            writer.save_time_step(dict(step=3, time=.15, dt=.05), fields, values)
            assert writer.tmp_file is not None
            np.testing.assert_array_equal(writer.tmp_file['data/-1/psi'][:], fields['psi'])
    assert solver.DataHandler is original
    assert not target.with_suffix('.h5.tmp').exists()
    with h5py.File(target, 'r') as file:
        assert 'running_state' not in file['data/0']
        assert file['data/1/running_state/dt'].shape == (count,)
        assert file['data/1/running_state/mu'].shape == (2, count)
        np.testing.assert_array_equal(file['data/1/psi'][:], fields['psi'])
    for key in values:
        np.testing.assert_array_equal(values[key], before[key])


def test_context_restored_on_exception():
    import tdgl.solver.solver as solver
    original = solver.DataHandler
    with pytest.raises(RuntimeError, match='forced'):
        with compact_recorder():
            raise RuntimeError('forced')
    assert solver.DataHandler is original
