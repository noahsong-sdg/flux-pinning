import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('diagnose_dense', SCRIPTS/'diagnose_dense.py')
diagnosis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagnosis)


def test_fft_matches_direct_finite_window_errors():
    rng = np.random.default_rng(42)
    x = rng.normal(size=(240, 7))+np.linspace(0, 3, 240)[:, None]
    lags = np.arange(8, 201)
    expected = [np.sqrt(np.mean((x[k:]-x[:-k])**2)/(2*np.mean((x-x.mean(axis=0))**2))) for k in lags]
    np.testing.assert_allclose(diagnosis.lag_curve(x, lags), expected, atol=1e-12, rtol=0)
    with pytest.raises(ValueError):
        diagnosis.lag_curve(np.ones((240, 2)), lags)
    with pytest.raises(ValueError):
        diagnosis.lag_curve(x, np.array([240]))


def test_out_of_range_period_and_discovery_transition_are_distinct():
    t = np.arange(600., 6600., 5.)
    x = np.c_[np.sin(2*np.pi*t/625), np.cos(2*np.pi*t/625)]
    curves, _ = diagnosis.diagnose(t, dict(density=x, field=x+[2, -3], voltage=x))
    mask = (t >= 3600) & (t < 6600)
    np.testing.assert_allclose(curves['3600:6600']['means']['field'], (x[mask]+[2, -3]).mean(axis=0))
    assert curves['3600:6600']['best_lag'] == 625
    assert curves['3600:6600']['best_score'] < 1e-6
    changed = x.copy()
    changed[t < 3000] += (3000-t[t < 3000, None])/200
    curves, _ = diagnosis.diagnose(t, dict(density=changed, field=changed, voltage=changed))
    discovery = curves['2400:3600']
    # A drift can make a short lag look good; test corruption at the true lag,
    # rather than incorrectly requiring every possible lag to have large error.
    assert discovery['best_lag'] != 625
    assert discovery['errors']['density'][list(diagnosis.LAGS).index(625)] > .25
    assert curves['3600:6600']['best_lag'] == 625
    assert curves['3600:6600']['cycles_at_best'] < 5


def test_fractional_lag_refinement_recovers_known_interpolated_period():
    t = np.arange(600., 6600., 2.5)
    x = np.c_[np.sin(2*np.pi*t/617), np.cos(2*np.pi*t/617)]
    series = dict(density=x, field=x, voltage=x)
    exact = diagnosis.direct_errors(t, series, 3600, 6600, 617)['density']
    coarse = diagnosis.direct_errors(t, series, 3600, 6600, 615)['density']
    assert exact < coarse and exact < 1e-3
