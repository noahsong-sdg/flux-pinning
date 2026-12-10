import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import h5py
import numpy as np
import pytest

from flux_pinning import replay_storage as storage
from flux_pinning.shared_storage import verify


def test_budget_boundary_includes_both_temporary_slots(tmp_path):
    path = tmp_path/'retained'
    with path.open('wb') as stream:
        stream.truncate(storage.ADMISSION_BYTES)
    assert storage.ADMISSION_BYTES+storage.RESERVE_BYTES == 320*1024**2
    # No single file can use the entire retained allowance.
    with pytest.raises(RuntimeError, match='cap exceeded'):
        storage.check(tmp_path)


def test_admission_boundary_with_individually_valid_files(tmp_path):
    for index, size in enumerate((64, 64, 56)):
        with (tmp_path/str(index)).open('wb') as stream:
            stream.truncate(size*1024**2)
    storage.admit(tmp_path)
    with (tmp_path/'2').open('ab') as stream:
        stream.write(b'!')
    with pytest.raises(RuntimeError, match='reservation exhausted'):
        storage.admit(tmp_path)


def test_publish_rejects_live_monitor_before_allocating_third_file(tmp_path):
    (tmp_path/'active-00.h5.tmp').write_bytes(b'live')
    with pytest.raises(RuntimeError, match='temporary file still present'):
        storage.publish(tmp_path, 0)
    assert not (tmp_path/'point-00.h5').exists()


def test_changed_device_preserves_new_transient_and_rejects_point(tmp_path):
    from test_shared_storage import fixture
    source, root = fixture(tmp_path)
    active = root/'active-00.h5'
    source.rename(active)
    with h5py.File(active, 'r+') as file:
        file['solution/device/mesh/sites'][0, 0] += 1
    with pytest.raises(ValueError, match='Dataset differs'):
        storage.publish(root, 0)
    assert active.exists() and not (root/'point-00.h5').exists()
    assert len(verify(root)['files']) == 1


@pytest.mark.parametrize('changed', ['source', 'backend'])
def test_retry_preflight_rejects_stale_source_or_backend(tmp_path, monkeypatch, changed):
    import hashlib
    import tdgl
    from flux_pinning import compact_storage, shared_storage
    directory = Path(__file__).parents[1]/'benchmarks/paper-reproduction'
    monkeypatch.syspath_prepend(str(directory))
    spec = importlib.util.spec_from_file_location('preflight_test', directory/'released_layout_retry.py')
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner.original, 'preflight', lambda: {})
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    monkeypatch.setattr(runner, 'REGISTRATION', tmp_path)
    members = {}
    for module in (compact_storage, storage, shared_storage):
        relative = f'src/flux_pinning/{module.__name__.split(".")[-1]}.py'
        path = tmp_path/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(Path(module.__file__).read_bytes())
        members[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    backend = {'solver/runner.py': hashlib.sha256(
        (Path(tdgl.__file__).parent/'solver/runner.py').read_bytes()).hexdigest()}
    (tmp_path/'freeze.json').write_text(json.dumps(dict(sha256=members, backend_sha256=backend)))
    runner.preflight()
    if changed == 'source':
        (tmp_path/relative).write_text('stale source')
    else:
        backend['solver/runner.py'] = '0'*64
        (tmp_path/'freeze.json').write_text(json.dumps(dict(sha256=members, backend_sha256=backend)))
    with pytest.raises(ValueError, match='Retry input changed|Storage backend changed'):
        runner.preflight()


def test_full_retry_real_writer_and_metadata_append_mocked_physics(tmp_path, monkeypatch):
    import tdgl
    import tdgl.solver.solver as solver
    from tdgl.solution.data import DynamicsData
    import flux_pinning.released_replay as core
    directory = Path(__file__).parents[1]/'benchmarks/paper-reproduction'
    monkeypatch.syspath_prepend(str(directory))
    spec = importlib.util.spec_from_file_location('retry_test', directory/'released_layout_retry.py')
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner, 'preflight', lambda: {})
    monkeypatch.setattr(runner.resource, 'setrlimit', lambda *args: None)

    def save_device(path):
        with h5py.File(path, 'x') as file:
            file['mesh/sites'] = np.array([[0., 0.]])

    device = SimpleNamespace(mesh=SimpleNamespace(sites=[0]),
        edge_lengths=np.array([.25]), points=np.array([[0, 6.4], [0, -6.4]]),
        probe_point_indices=np.array([0, 1]), to_hdf5=save_device)
    monkeypatch.setattr(core, 'make_device', lambda: device)
    calls = []

    def saved_solve(dev, options, **kwargs):
        calls.append(kwargs)
        assert options.skip_time == options.solve_time == 400
        assert options.dt_init == 1e-6 and options.dt_max == .1 and options.adaptive
        assert not options.include_screening and options.terminal_psi == 0
        assert options.field_units == 'mT' and options.current_units == 'uA'
        assert options.save_every == 1000000 and not options.pause_on_interrupt
        assert kwargs['seed_solution'] is None and kwargs['applied_vector_potential'] == .1
        current = kwargs['terminal_currents']['source']
        assert kwargs['terminal_currents']['drain'] == -current
        with solver.DataHandler(options.output_file) as writer:
            writer.save_time_step(dict(step=1, time=400.1, dt=400.1),
                dict(psi=np.ones(1, dtype=complex)),
                dict(dt=np.array([[1., 99., 300.1, 0.]]),
                     mu=np.array([[current/500]*3+[0.], [0.]*4]), theta=np.zeros((2, 4))))
            # Metadata is appended before DataHandler.__exit__, while tmp exists.
            assert Path(options.output_file+'.tmp').exists()
            with h5py.File(options.output_file, 'r+') as file, h5py.File(tmp_path/'shared-geometry.h5') as shared:
                shared.copy('device', file.create_group('solution'))
                file['solution'].attrs['current'] = current
                dynamics = DynamicsData.from_hdf5(file)
        assert not Path(options.output_file+'.tmp').exists()
        return SimpleNamespace(dynamics=dynamics, tdgl_data=SimpleNamespace(psi=np.ones(1)))

    monkeypatch.setattr(tdgl, 'solve', saved_solve)
    runner.worker(tmp_path)
    ledger = json.loads((tmp_path/'ledger.json').read_text())
    assert ledger['status'] == 'complete' and ledger['attempts'] == len(calls) == 27
    assert [row['layout_index'] for row in ledger['results']] == [2, 0, 117]
    assert len(verify(tmp_path)['files']) == 28
    assert not list(tmp_path.glob('active-*')) and not list(tmp_path.glob('*.npz'))
    for index in range(27):
        point = json.loads((tmp_path/f'point-{index:02d}.json').read_text())
        with h5py.File(tmp_path/f'point-{index:02d}.h5') as file:
            assert point['current_uA'] == file['solution'].attrs['current']
            assert point['mean_voltage'] == pytest.approx(point['current_uA']/500)
