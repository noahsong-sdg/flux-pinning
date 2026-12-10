"""Prospective released-layout replay. Importing this module never calls TDGL."""
from dataclasses import asdict, dataclass
import math
from typing import Callable


@dataclass(frozen=True)
class Measurement:
    current_uA: float
    mean_voltage: float


def recover_bracket(evaluate: Callable[[float], Measurement]) -> dict:
    """One fixed evaluator; two endpoints and at most seven midpoint solves.

    A bracket is an operational finite-window crossing, not a confidence interval.
    Exceptions propagate: failed solves are never valid measurements.
    """
    points = []

    def sample(current):
        point = evaluate(current)
        if point.current_uA != current:
            raise ValueError('Voltage belongs to a different current')
        if not math.isfinite(point.mean_voltage):
            raise ValueError('Nonfinite voltage')
        points.append(asdict(point))
        return point.mean_voltage

    low, high = 0., 15.
    vl, vh = sample(low), sample(high)
    if not vl < .02 <= vh:
        return dict(status='unbracketed', points=points, bracket_uA=None)
    for _ in range(7):
        mid = (low + high) / 2
        voltage = sample(mid)
        if voltage < .02:
            low, vl = mid, voltage
        else:
            high, vh = mid, voltage
    return dict(status='bracketed', points=points, bracket_uA=[low, high],
                width_uA=high-low)


def voltage_mean(time, dt, voltage) -> float:
    """Source convention: signed, dt-weighted samples with time >=100."""
    import numpy as np
    t, weights, v = (np.asarray(x, dtype=float) for x in (time, dt, voltage))
    if (t.ndim != 1 or len(t) < 2 or weights.shape != t.shape or v.shape != t.shape
            or not all(np.isfinite(x).all() for x in (t, weights, v))
            or np.any(np.diff(t) <= 0) or np.any(weights <= 0)
            or t[0] > 100 or t[-1] < 400):
        raise ValueError('Invalid or incomplete recorded trace')
    selected = t >= 100
    return float(np.average(v[selected], weights=weights[selected]))


def make_device():
    """Author orientation/contacts with fixed .5xi mesh; no generic Config reuse."""
    import tdgl
    from tdgl.geometry import box
    layer = tdgl.Layer(coherence_length=.5, london_lambda=2., thickness=.05,
                       gamma=1., u=5.79)  # conductivity None: raw voltage only
    film = tdgl.Polygon('film', points=box(8., 16.)).resample(401).buffer(0)
    source = tdgl.Polygon('source', points=box(8.8, .16)).translate(dy=8.)
    drain = source.scale(yfact=-1).set_name('drain')
    device = tdgl.Device('square', layer=layer, film=film, terminals=[source, drain],
                         probe_points=[(0., 6.4), (0., -6.4)], length_units='um')
    device.make_mesh(max_edge_length=.25, smooth=100)
    return device


def epsilon_function(defects):
    """Keep the released ellipse predicate, including its closed boundary."""
    def epsilon(r):
        x, y = r
        for active, xc, yc, rx, ry, theta, value in defects:
            if active and ((((x-xc)*math.cos(theta)+(y-yc)*math.sin(theta))/rx)**2
                           + (((y-yc)*math.cos(theta)-(x-xc)*math.sin(theta))/ry)**2 <= 1):
                return value
        return 1.
    return epsilon
