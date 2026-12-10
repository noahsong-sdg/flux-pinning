import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('window_cycle', SCRIPTS/'window_cycle.py')
cycle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cycle)


def fixture(period=100):
    t = np.arange(12000.)
    theta = 2*np.pi*t/period
    wave = np.c_[np.sin(theta), np.cos(theta)]
    series = dict(density=.8+.1*wave, field=.004*wave, voltage=.03*wave[:, :1])
    nodes = np.arange(12001.)
    bins = .03*period/(2*np.pi)*(np.cos(2*np.pi*nodes[:-1]/period)-np.cos(2*np.pi*nodes[1:]/period))
    return series, bins


def test_known_cycles_tail_integral_and_fixed_mean_band():
    from validate_window_cycle import wilson, state
    series, bins = fixture()
    result = cycle.evaluate(series, bins, series)
    assert result['accepted'] and result['selection']['start'] == 0
    assert result['selection']['period'] == 100
    assert abs(result['mean']) < 1e-14
    stats = cycle.cycle_stats(np.arange(603.), 100)
    assert stats['count'] == 6 and stats['omitted'] == 3
    assert stats['mean'] == np.arange(600.).mean()
    assert state(0., .018, .02) == 'unresolved'
    assert state(0., .025, .02) == 'above'
    assert state(0., -.025, .02) == 'above'
    assert wilson(500, 500)[0] >= .99
    assert wilson(0, 1000)[1] <= .01


def test_past_only_commitment_and_no_restart_after_future_change():
    series, bins = fixture()
    history = {k: x[:6000].copy() for k, x in series.items()}
    selected = cycle.select(history, bins[:6000])
    changed = {k: x.copy() for k, x in series.items()}
    changed['voltage'][6000:] += .02
    altered_bins = bins.copy()
    altered_bins[6000:] += .02
    result = cycle.evaluate(changed, altered_bins, changed)
    assert result['selection'] == selected
    assert not result['accepted'] and 'cross_voltage_mean' in result['reasons']
    assert selected['start'] == 0  # No attempt to restart at the later level.
    with pytest.raises(ValueError):
        cycle.select(series, bins)


def test_spatial_mean_shift_is_vectorial_and_detects_accumulated_drift():
    series, bins = fixture()
    drift = np.arange(12000)[:, None]/12000
    changed = {k: x.copy() for k, x in series.items()}
    changed['density'] += np.c_[.3*drift[:, 0], -.3*drift[:, 0]]
    changed['field'] += np.c_[.012*drift[:, 0], -.012*drift[:, 0]]
    assert not cycle.evaluate(changed, bins, changed)['accepted']
    # Opposite component shifts cancel as a scalar, but not as mean vectors.
    a = series['field'][:6000]
    assert cycle.mean_shift(a, a+[.004, -.004]) > .25
    flat = {k: np.zeros_like(x) for k, x in series.items()}
    assert not cycle.evaluate(flat, bins, flat)['accepted']


def test_fft_lag_choice_and_exact_analytic_voltage_integrals():
    from cycle_signals import FAMILIES, phase_and_integral, voltage_primitive
    series, _ = fixture(117)
    assert cycle.choose_lag({k: x[:6000] for k, x in series.items()}) == 117
    for family in FAMILIES:
        # Derivative of the primitive at points away from intentional jumps.
        for t in (100., 4300., 9300., 11500.):
            eps = 1e-3
            derivative = np.diff(voltage_primitive(np.array([t-eps, t+eps]), family, .37))[0]/(2*eps)
            theta, _ = phase_and_integral(np.array([t]), family, .37)
            point = .03*np.sin(2*theta[0] if family == 'alternating' else theta[0])
            if family == 'transition' and t < 2500:
                point += .02
            if family == 'decay':
                point += .03*np.exp(-t/2000)
            if family == 'drift':
                point += .03*t/12000
            if family == 'future_jump' and t >= 6000 or family == 'late_jump' and t >= 11000:
                point += .02
            np.testing.assert_allclose(derivative, point, atol=1e-8, rtol=0)
    with pytest.raises(ValueError):
        cycle.resample(np.array([0., 5.]), {'voltage': np.ones((2, 1))}, np.array([0., 6.]))


def test_stale_frozen_source_blocks_validation_before_output(tmp_path, monkeypatch):
    import json
    from validate_window_cycle import run
    monkeypatch.chdir(tmp_path)
    Path('source.py').write_text('stale snapshot')
    frozen = Path('freeze.json')
    frozen.write_text(json.dumps(dict(files={'source.py': 'different snapshot hash'})))
    out = Path('outputs')
    with pytest.raises(AssertionError):
        run(frozen, out)
    assert not out.exists()
