import math
import pytest
from flux_pinning.released_replay import Measurement, recover_bracket, voltage_mean, epsilon_function


def test_independent_threshold_bracket_and_budget():
    result = recover_bracket(lambda current: Measurement(current, current / 500))
    assert result['status'] == 'bracketed'
    low, high = result['bracket_uA']
    assert low < 10 <= high
    assert high-low == 15/128
    assert len(result['points']) == 9


def test_stale_pre_fix_measurement_rejected():
    def stale(current):
        return Measurement(7.5 if current == 11.25 else current,
                           0. if current <= 7.5 else .02)
    with pytest.raises(ValueError, match='different current'):
        recover_bracket(stale)


@pytest.mark.parametrize('value', [math.nan, math.inf, -math.inf])
def test_nonfinite_rejected(value):
    with pytest.raises(ValueError, match='Nonfinite'):
        recover_bracket(lambda current: Measurement(current, value))


def test_unbracketed_and_solver_failure():
    assert recover_bracket(lambda current: Measurement(current, 0))['status'] == 'unbracketed'
    def fail(current):
        raise RuntimeError('solver failed')
    with pytest.raises(RuntimeError, match='solver failed'):
        recover_bracket(fail)


def test_weighted_signed_mean():
    assert voltage_mean([0, 100, 400], [1, 1, 3], [900, -.01, -.03]) == pytest.approx(-.025)


@pytest.mark.parametrize('time,dt,v', [([0, 100, 399], [1]*3, [0]*3),
    ([0, 100, 400], [1, 0, 1], [0]*3), ([0, 400, 100], [1]*3, [0]*3),
    ([0, 100, 400], [1]*3, [0, math.nan, 0]), ([0, 400], [1], [0, 0])])
def test_bad_or_incomplete_traces(time, dt, v):
    with pytest.raises(ValueError, match='trace'):
        voltage_mean(time, dt, v)


def test_binary_radius_boundary():
    epsilon = epsilon_function([[1, 0, 0, .5, .5, 0, -1]])
    assert epsilon([.5, 0]) == -1
    assert epsilon([.50001, 0]) == 1


def test_geometry_without_meshing_or_solving(monkeypatch):
    import tdgl
    from flux_pinning.released_replay import make_device
    calls = []
    monkeypatch.setattr(tdgl.Device, 'make_mesh', lambda self, **kw: calls.append(kw))
    monkeypatch.setattr(tdgl, 'solve', lambda *a, **kw: pytest.fail('TDGL solve forbidden'))
    device = make_device()
    assert calls == [dict(max_edge_length=.25, smooth=100)]
    assert device.layer.conductivity is None
    assert device.probe_points.tolist() == [[0., 6.4], [0., -6.4]]
    assert device.layer.coherence_length == .5


def test_full_replay_with_scalar_mock_only(tmp_path, monkeypatch):
    import importlib.util
    import json
    from pathlib import Path
    from types import SimpleNamespace
    import numpy as np
    import tdgl
    import flux_pinning.released_replay as core
    path = Path(__file__).parents[1]/'benchmarks/paper-reproduction/released_layout_replay.py'
    spec = importlib.util.spec_from_file_location('replay_worker', path)
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner, 'preflight', lambda: {})
    monkeypatch.setattr(runner.resource, 'setrlimit', lambda *a: None)
    device = SimpleNamespace(mesh=SimpleNamespace(sites=[0]),
        edge_lengths=np.array([.25]), points=np.array([[0, 6.4], [0, -6.4]]),
        probe_point_indices=np.array([0, 1]), to_hdf5=lambda path: Path(path).write_bytes(b'mocked mesh'))
    monkeypatch.setattr(core, 'make_device', lambda: device)
    calls = []
    def scalar_solve(dev, options, **kwargs):
        calls.append(kwargs)
        assert options.skip_time == options.solve_time == 400
        assert options.dt_max == .1 and options.terminal_psi == 0
        assert kwargs['seed_solution'] is None
        assert kwargs['applied_vector_potential'] == .1
        current = kwargs['terminal_currents']['source']
        dynamics = SimpleNamespace(time=np.array([0, 100, 400]), dt=np.ones(3),
            voltage=lambda: np.full(3, current/500), mean_voltage=lambda **kw: current/500)
        return SimpleNamespace(dynamics=dynamics, tdgl_data=SimpleNamespace(psi=np.ones(1)))
    monkeypatch.setattr(tdgl, 'solve', scalar_solve)
    runner.worker(tmp_path)
    ledger = json.loads((tmp_path/'ledger.json').read_text())
    assert ledger['status'] == 'complete' and ledger['attempts'] == len(calls) == 27
    assert [r['layout_index'] for r in ledger['results']] == [2, 0, 117]
    assert len(list(tmp_path.glob('trace-*.npz'))) == 27
