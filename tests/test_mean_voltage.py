import numpy as np
import pytest

from flux_pinning.mean_voltage import equal_time_bins, interval_state, mean_diagnostics


def test_exact_overlap_clips_overshoot_and_preserves_integral():
    dt = np.full(65, .75)
    values = np.arange(65, dtype=float)
    bins = equal_time_bins(np.cumsum(dt), dt, values, 48)
    assert bins.mean() == pytest.approx(np.average(values[:64], weights=dt[:64]))
    assert bins[0] == pytest.approx(.25)


def test_constant_and_endpoint_integral_not_voltage_interpolation():
    dt = np.full(97, .5)
    values = np.arange(97)*.5
    bins = equal_time_bins(np.cumsum(dt), dt, values, 48)
    np.testing.assert_allclose(bins, np.arange(48)+.25)
    np.testing.assert_allclose(equal_time_bins(np.cumsum(dt), dt, values*0+3, 48), 3)


def test_incomplete_and_stale_time_convention_rejected():
    dt = np.ones(48)
    with pytest.raises(ValueError, match='alignment'):
        equal_time_bins(np.arange(48), dt, dt, 48)
    with pytest.raises(ValueError, match='Incomplete'):
        equal_time_bins(np.cumsum(dt), dt, dt, 96)


def test_fixed_band_and_negative_dc_sign():
    result = mean_diagnostics(np.zeros(2400))
    assert result['eligible']
    assert result['accuracy_band_V0'] == [-.005, .005]
    assert interval_state(-.035, -.025, .02) == 'above'
    assert interval_state(.015, .025, .02) == 'unresolved'


def test_slow_drift_is_unresolved_not_a_score():
    result = mean_diagnostics(np.linspace(0, .03, 2400))
    assert not result['eligible']
    assert not result['checks']['resolved_low_frequency']
    assert result['classifications']['0.02'] == 'unresolved'


def test_integrated_nonzero_constant_is_not_false_slow_drift():
    dt = np.full(240001, .01)
    bins = equal_time_bins(np.cumsum(dt), dt, dt*0+.03, 2400)
    result = mean_diagnostics(bins)
    assert result['mean_V0'] == pytest.approx(.03)
    assert result['eligible']


def test_real_signal_slow_energy_includes_nyquist_multiplicity():
    i = np.arange(2400)
    result = mean_diagnostics(np.cos(2*np.pi*i/2400)+np.cos(np.pi*i))
    assert result['slow_power_fraction'] == pytest.approx(1/3)
