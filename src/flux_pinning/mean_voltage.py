"""Prospective finite-precision diagnostics, not a universal TDGL confidence interval."""
import numpy as np
from scipy.stats import t as student_t

DELTA = .005
THRESHOLDS = (.02, .08)
QUANTILES = {count: float(student_t.ppf(.995, count-1)) for count in (48, 24, 12)}


def equal_time_bins(time, dt, voltage, duration):
    """Integrate right-endpoint piecewise-constant samples on exact [0,T]."""
    time, dt, voltage = map(np.asarray, (time, dt, voltage))
    if (time.ndim != 1 or time.shape != dt.shape or time.shape != voltage.shape
            or len(time) < 4 or not all(np.isfinite(a).all() for a in (time, dt, voltage))
            or np.any(dt <= 0) or np.any(np.diff(time) <= 0)):
        raise ValueError('Invalid raw trace.')
    if duration <= 0 or duration != int(duration) or int(duration) % 48:
        raise ValueError('Duration must be a positive multiple of 48 time units.')
    nodes = np.r_[0., np.cumsum(dt)]
    if not np.allclose(time, nodes[1:], rtol=0, atol=1e-6) or nodes[-1] < duration:
        raise ValueError('Incomplete trace or inconsistent time/dt alignment.')
    integral = np.r_[0., np.cumsum(voltage * dt)]
    # Linear interpolation of the INTEGRAL gives exact interval-overlap weights.
    return np.diff(np.interp(np.arange(int(duration)+1), nodes, integral))


def interval_state(lower, upper, threshold):
    if max(abs(lower), abs(upper)) < threshold:
        return 'below'
    if lower >= threshold or upper <= -threshold:
        return 'above'
    return 'unresolved'


def mean_diagnostics(bins):
    """Fixed accuracy band plus conservative, correlation-sensitive eligibility checks."""
    x = np.asarray(bins, dtype=float)
    if x.ndim != 1 or len(x) < 48 or len(x) % 48 or not np.isfinite(x).all():
        raise ValueError('Need finite unit-time bins with length divisible by 48.')
    mean = float(x.mean())
    centered = x-mean
    # Cumulative integration of a constant can leave floating-point-scale drift.
    flat_floor = 64*np.finfo(float).eps*len(x)*max(1., abs(mean))
    if np.ptp(x) <= flat_floor:
        centered = np.zeros_like(x)
    estimates = []
    for count in (48, 24, 12):
        batches = centered.reshape(count, -1).mean(axis=1)
        se = float(batches.std(ddof=1)/np.sqrt(count))
        left, right = batches[:-1], batches[1:]
        rho = (float(np.corrcoef(left, right)[0, 1])
               if np.ptp(left) > 0 and np.ptp(right) > 0 else 0.)
        estimates.append(dict(block_time=len(x)//count, count=count, se=se,
                              nominal_99_halfwidth=float(QUANTILES[count]*se),
                              lag1=rho))
    halfwidth = max(e['nominal_99_halfwidth'] for e in estimates)
    spectrum = abs(np.fft.rfft(centered))**2
    spectrum[1:-1] *= 2  # Interior rFFT frequencies represent +/- frequency pairs.
    power = float(spectrum[1:].sum())
    slow_fraction = float(spectrum[1:8].sum()/power) if power else 0.
    half_difference = float(abs(centered[:len(x)//2].mean()-centered[len(x)//2:].mean()))
    checks = dict(precision=halfwidth <= DELTA,
                  batch_growth=estimates[-1]['se'] <= 2*estimates[-2]['se']+1e-15,
                  batch_correlation=abs(estimates[-1]['lag1']) <= .6,
                  resolved_low_frequency=slow_fraction <= .2,
                  half_window_agreement=half_difference <= 2*DELTA)
    eligible = all(checks.values())
    lower, upper = mean-DELTA, mean+DELTA
    variance = float(centered.var(ddof=1))
    return dict(mean_V0=mean, accuracy_band_V0=[lower, upper], delta_V0=DELTA,
                nominal_99_halfwidth_V0=halfwidth, batch_estimates=estimates,
                correlation_time_proxy=float(len(x)*max(e['se'] for e in estimates)**2
                                             / (2*variance)) if variance else 0.,
                slow_power_fraction=slow_fraction, half_difference_V0=half_difference,
                checks=checks, eligible=eligible,
                classifications={str(t): interval_state(lower, upper, t) if eligible
                                 else 'unresolved' for t in THRESHOLDS})
