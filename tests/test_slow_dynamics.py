"""Known-signal checks of exploratory diagnostics, not new qualification criteria."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location('slow', Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction/diagnose_slow.py')
slow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(slow)


def test_overlap_integration_and_invalid_trace():
    np.testing.assert_allclose(slow.integrate([.7, 1.4, 2.1], [.7]*3, [1, 3, 5], 2), [1.6, 4.2])
    with pytest.raises(ValueError):
        slow.integrate([.7, 1.4], [.7]*2, [1, 3], 2)


def test_stationary_and_nonstationary_signals():
    t = np.arange(2400)+.5
    stationary = .05+.03*np.sin(2*np.pi*t/120)
    stats = slow.window_stats(stationary)
    assert stats['dominant_period'] == 120
    assert stats['repeat_rms'] < 1e-14
    peaks = slow.cycles(stationary, 0, 10)
    # Two equal-height adjacent bins can exchange peak identity at rounding scale.
    # Event timing is quantized to the averaging width, unlike the FFT period.
    np.testing.assert_allclose(peaks['intervals'], 120, atol=10)
    assert np.median(peaks['intervals']) == 120
    decaying = .05+.03*np.exp(-t/600)*np.sin(2*np.pi*t/120)
    drifting = stationary+t*.00001
    switching = .05+np.where(t < 1200, .03, .015)*np.sin(2*np.pi*t/120)
    assert slow.window_stats(decaying[:600])['sd'] > 5*slow.window_stats(decaying[-600:])['sd']
    assert slow.window_stats(drifting[-600:])['mean'] > slow.window_stats(drifting[:600])['mean']+.01
    assert slow.window_stats(switching[:600])['sd'] == pytest.approx(2*slow.window_stats(switching[-600:])['sd'])
