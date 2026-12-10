import importlib.util
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location('dense', Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction/dense_metrics.py')
dense = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dense)


def test_known_periods_and_alternating_spatial_cycles():
    t = np.arange(600, 6600, 5)
    for period in (80, 500):
        x = np.c_[np.sin(2*np.pi*t/period), np.cos(2*np.pi*t/period)]
        result = dense.recurrence(t, dict(density=x, field=2*x, voltage=x[:, :1]))
        assert result['passed'] and result['period'] == period
    x = np.c_[np.sin(2*np.pi*t/160), np.cos(2*np.pi*t/160)]
    v = np.sin(2*np.pi*t/80)[:, None]
    result = dense.recurrence(t, dict(density=x, field=x, voltage=v))
    assert result['passed'] and result['period'] == 160


def test_drift_chirp_decay_and_degenerate_records():
    t = np.arange(600, 6600, 5)
    for x in (t[:, None], np.sin(2*np.pi*(t/100+t*t/2e6))[:, None], np.exp(-t[:, None]/500)):
        assert not dense.recurrence(t, dict(density=x, field=x, voltage=x))['passed']
    assert dense.recurrence(t, dict(density=np.ones((len(t), 1))))['status'] == 'unresolved_degenerate'


def test_interpolation_no_extrapolation_and_fixed_holdout_lag():
    with pytest.raises(ValueError):
        dense.interpolate(np.arange(3), {'x': np.arange(3)}, np.arange(4))
    t = np.arange(600, 6600, 5)
    x = np.sin(2*np.pi*t/80)[:, None]
    result = dense.recurrence(t, dict(density=x, field=x, voltage=x), selected=120)
    assert result['period'] == 120 and not result['passed']


def test_raw_voltage_variance_and_grid_interpolation(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
    from analyze_dense import voltage_moments, grid_map
    raw = dict(time=np.arange(.5, 48.5, .5), dt=np.full(96, .5), voltage_V0=np.tile([0., 2.], 48))
    first, second = voltage_moments(raw, 48)
    assert first.var() == 0  # Means alone lose all within-bin fluctuations.
    assert second.mean()-first.mean()**2 == 1
    sites = np.array([[-16., -8.], [16., -8.], [16., 8.], [-16., 8.]])
    grid, _, vertices, weights = grid_map(sites, np.array([[0, 1, 2], [0, 2, 3]]))
    linear = 2*sites[:, 0]+3*sites[:, 1]+7
    np.testing.assert_allclose(np.sum(weights*linear[vertices], axis=1), 2*grid[:, 0]+3*grid[:, 1]+7, atol=1e-12)


def test_provenance_serialization_before_solver_failure(tmp_path, monkeypatch):
    import json
    from dataclasses import asdict
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
    import run_dense as runner
    monkeypatch.chdir(tmp_path)
    config = dict(physics=dict(skip_time=600, solve_time=6000, max_wall_seconds=3500),
                  currents_Jdp=[.375], save_every=500, minimum_free_bytes=0, file_cap_bytes=3*1024**3)
    Path('config.json').write_text(json.dumps(config))
    Path('dense-freeze.json').write_text(json.dumps(dict(files={})))
    Path('.venv/full-qualification').mkdir(parents=True)
    ref = Path('mean-reference-results')
    ref.mkdir()
    c = runner.Config(**config['physics'])
    runner.make_device(c).to_hdf5(str(ref/'device.h5'))
    backend = {name: runner.sha(Path(runner.tdgl.__file__).parent/name)
               for name in ('device/device.py', 'solver/solver.py', 'finite_volume/mesh.py')}
    (ref/'provenance.json').write_text(json.dumps(dict(physics=asdict(c), backend_sha256=backend)))
    def stop_before_solver(*args, **kwargs):
        raise RuntimeError('intentional solver boundary')
    monkeypatch.setattr(runner.tdgl, 'solve', stop_before_solver)
    with pytest.raises(RuntimeError, match='intentional solver boundary'):
        runner.run(Path('config.json'), Path('output'))
    provenance = json.loads(Path('output/provenance.json').read_text())
    assert all(type(i) is int for i in provenance['probe_indices'])
    assert json.loads(Path('output/failure.json').read_text())['attempts'] == 1
