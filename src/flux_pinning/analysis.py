"""No interpolation precision is invented: return the sampled crossing bracket."""
import numpy as np


def summarize_trace(time, dt, voltage, expected_time):
    t, w, v = map(np.asarray, (time, dt, voltage))
    if t.ndim != 1 or len(t) < 4 or t.shape != w.shape or t.shape != v.shape:
        raise ValueError('Missing or malformed voltage trace.')
    if not all(np.isfinite(a).all() for a in (t, w, v)) or np.any(w <= 0) or np.any(np.diff(t) <= 0):
        raise ValueError('Nonfinite trace or invalid time steps.')
    if t[-1] < expected_time or t[0] > max(1., expected_time * .01):
        raise ValueError('Incomplete solve; cannot assign a score.')
    # Four time blocks reveal drift/oscillations; this is not an iid error bar.
    edges = np.linspace(t[0], t[-1], 5)
    blocks = []
    for i in range(4):
        mask = (t >= edges[i]) & ((t <= edges[i+1]) if i == 3 else (t < edges[i+1]))
        if not mask.any():
            raise ValueError('Empty averaging block.')
        blocks.append(float(np.average(v[mask], weights=w[mask])))
    return dict(mean_V0=float(np.average(v, weights=w)), block_means_V0=blocks,
                block_span_V0=float(np.ptp(blocks)))


def critical_bracket(currents, voltages, threshold):
    j, v = map(np.asarray, (currents, voltages))
    if j.ndim != 1 or j.shape != v.shape or len(j) < 2 or np.any(np.diff(j) <= 0):
        raise ValueError('Need a strictly increasing sweep.')
    if not np.isfinite(j).all() or not np.isfinite(v).all() or not np.isfinite(threshold) or threshold <= 0:
        raise ValueError('Cannot score invalid data.')
    above = np.abs(v) >= threshold
    if above[0]:
        return dict(status='below_range', lower=None, upper=float(j[0]))
    if not above.any():
        return dict(status='above_range', lower=float(j[-1]), upper=None)
    k = int(np.flatnonzero(above)[0])
    if not above[k:].all():
        return dict(status='nonmonotone_crossing', lower=None, upper=None)
    return dict(status='bracketed', lower=float(j[k-1]), upper=float(j[k]),
                midpoint=float((j[k-1]+j[k])/2), half_width=float((j[k]-j[k-1])/2))
