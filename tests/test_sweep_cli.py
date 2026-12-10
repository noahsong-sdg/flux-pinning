"""CLI and completion regressions; solver and plot I/O are mocked."""
import json
import signal
import sys
from types import SimpleNamespace
from pathlib import Path

import numpy as np
import pytest

from flux_pinning.physics import Config
from flux_pinning import sweep


@pytest.mark.parametrize('seconds', [0.5, 1.0, True, False, 0, -1])
def test_wall_limit_requires_positive_integer(seconds):
    with pytest.raises(ValueError, match='positive integer'):
        Config(max_wall_seconds=seconds)


def test_cli_defaults_outside_checkout(tmp_path, monkeypatch):
    original = Path(__file__).resolve().parents[1] / 'configs' / 'clean.json'
    expected = Config(**json.loads(original.read_text()))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, 'argv', ['flux-sweep', '--out', 'new-run'])
    seen = []
    monkeypatch.setattr(sweep, 'run', lambda config, out: seen.append((config, out)))
    sweep.main()
    assert seen[0][0] == expected
    assert seen[0][1] == Path('new-run')


def test_cli_explicit_config_is_preserved(tmp_path, monkeypatch):
    config = tmp_path / 'config.json'
    config.write_text(json.dumps({'max_wall_seconds': 17}))
    monkeypatch.setattr(sys, 'argv', ['flux-sweep', '--config', str(config), '--out', str(tmp_path / 'new')])
    seen = []
    monkeypatch.setattr(sweep, 'run', lambda c, out: seen.append(c))
    sweep.main()
    assert seen[0].max_wall_seconds == 17


@pytest.fixture
def timer(monkeypatch):
    previous = object()
    state = dict(handler=previous, alarms=[])
    monkeypatch.setattr(signal, 'getsignal', lambda _: state['handler'])
    def set_handler(_, value):
        old = state['handler']
        state['handler'] = value
        return old
    monkeypatch.setattr(signal, 'signal', set_handler)
    monkeypatch.setattr(signal, 'alarm', lambda seconds: state['alarms'].append(seconds))
    return previous, state


def test_timer_setup_failure_records_failure_and_restores_handler(tmp_path, monkeypatch, timer):
    previous, state = timer
    def alarm(seconds):
        state['alarms'].append(seconds)
        if seconds:
            raise OSError('timer unavailable')
    monkeypatch.setattr(signal, 'alarm', alarm)
    monkeypatch.setattr(sweep, 'make_device', lambda _: pytest.fail('must not reach geometry'))
    out = tmp_path / 'failed'
    with pytest.raises(OSError, match='timer unavailable'):
        sweep.run(Config(), out)
    assert state['handler'] is previous
    assert state['alarms'] == [600, 0]
    assert json.loads((out / 'failure.json').read_text())['completed_points'] == 0
    assert not (out / 'summary.json').exists()


@pytest.mark.parametrize('plot_fails', [False, True])
def test_success_receipt_follows_plot_and_timer_cleanup(tmp_path, monkeypatch, timer, plot_fails):
    previous, state = timer
    out = tmp_path / 'run'
    source = tmp_path / 'tdgl'
    for name in ('device/device.py', 'solver/solver.py', 'finite_volume/mesh.py'):
        path = source / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text('mock source')
    monkeypatch.setattr(sweep.tdgl, '__file__', str(source / '__init__.py'))
    mesh = SimpleNamespace(sites=np.zeros((2, 2)), elements=np.zeros((1, 3)))
    device = SimpleNamespace(edge_lengths=np.array([1.]), mesh=mesh,
                             to_hdf5=lambda path: None)
    monkeypatch.setattr(sweep, 'make_device', lambda _: device)
    monkeypatch.setattr(sweep, 'scales', lambda c, d: dict(Idp_uA=1., B_mT=0.))
    monkeypatch.setattr(sweep, 'epsilon_function', lambda _: None)
    dynamics = SimpleNamespace(time=np.array([1., 2.]), dt=np.ones(2), voltage=lambda: np.zeros(2))
    solution = SimpleNamespace(dynamics=dynamics, tdgl_data=SimpleNamespace(psi=np.ones(2)))
    monkeypatch.setattr(sweep.tdgl, 'SolverOptions', lambda **kwargs: kwargs)
    monkeypatch.setattr(sweep.tdgl, 'solve', lambda *args, **kwargs: solution)
    monkeypatch.setattr(sweep, 'summarize_trace', lambda *args: dict(mean_V0=0., block_means_V0=[0., 0.]))
    monkeypatch.setattr(sweep, 'critical_bracket', lambda *args: dict(status='above_range'))
    monkeypatch.setattr(sweep.platform, 'system', lambda: 'Linux')
    def savefig(path, **kwargs):
        assert not (out / 'summary.json').exists()
        if plot_fails:
            raise OSError('plot failed')
        path.write_bytes(b'mock plot')
    fig = SimpleNamespace(tight_layout=lambda: None, savefig=savefig)
    ax = SimpleNamespace(plot=lambda *a, **k: None, axhline=lambda *a, **k: None,
                         set=lambda **k: None, legend=lambda: None)
    monkeypatch.setattr(sweep.plt, 'subplots', lambda **kwargs: (fig, ax))
    monkeypatch.setattr(sweep.plt, 'close', lambda _: None)
    write_json = sweep.write_json
    def write(path, data):
        if path.name == 'summary.json':
            assert state['handler'] is previous
            assert state['alarms'][-1] == 0
            assert (out / 'iv.png').exists()
        write_json(path, data)
    monkeypatch.setattr(sweep, 'write_json', write)
    if plot_fails:
        with pytest.raises(OSError, match='plot failed'):
            sweep.run(Config(), out)
        assert not (out / 'summary.json').exists()
        assert json.loads((out / 'failure.json').read_text())['status'] == 'failed'
    else:
        sweep.run(Config(), out)
        assert json.loads((out / 'summary.json').read_text())['status'] == 'complete'
        assert not (out / 'failure.json').exists()
    assert state['handler'] is previous
    assert state['alarms'] == [600, 0]


def test_existing_output_preserves_historical_summary(tmp_path):
    out = tmp_path / 'existing'
    out.mkdir()
    summary = out / 'summary.json'
    original = b'{"status":"complete","protocol":"historical"}\n'
    summary.write_bytes(original)
    with pytest.raises(FileExistsError):
        sweep.run(Config(), out)
    assert summary.read_bytes() == original
    assert not (out / 'failure.json').exists()
