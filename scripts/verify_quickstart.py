"""Upstream pyTDGL quickstart zero-field example; see THIRD_PARTY.md."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import json, time, resource
import argparse
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import tdgl
from tdgl.geometry import box, circle
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, default=Path('results/quickstart'))
out = parser.parse_args().out
out.mkdir(parents=True, exist_ok=False)
tempdir = SimpleNamespace(name=str(out))
start = time.perf_counter()
length_units = "um"
# Material parameters
xi = 0.5
london_lambda = 2
d = 0.1
layer = tdgl.Layer(coherence_length=xi, london_lambda=london_lambda, thickness=d, gamma=1)

# Device geometry
total_width = 5
total_length = 3.5 * total_width
link_width = total_width / 3
# Outer geometry of the film
right_notch = (
    tdgl.Polygon(points=box(total_width))
    .rotate(45)
    .translate(dx=(np.sqrt(2) * total_width + link_width) / 2)
)
left_notch = right_notch.scale(xfact=-1)
film = (
    tdgl.Polygon("film", points=box(total_width, total_length))
    .difference(right_notch, left_notch)
    .resample(401)
    .buffer(0)
)
# Holes in the film
round_hole = (
    tdgl.Polygon("round_hole", points=circle(link_width / 2))
    .translate(dy=total_length / 5)
)
square_hole = (
    tdgl.Polygon("square_hole", points=box(link_width))
    .rotate(45)
    .translate(dy=-total_length / 5)
)
# Current terminals
source = (
    tdgl.Polygon("source", points=box(1.1 * total_width, total_length / 100))
    .translate(dy=total_length / 2)
)
drain = source.scale(yfact=-1).set_name("drain")
#  Voltage measurement points
probe_points = [(0, total_length / 2.5), (0, -total_length / 2.5)]

device = tdgl.Device(
    "weak_link",
    layer=layer,
    film=film,
    holes=[round_hole, square_hole],
    terminals=[source, drain],
    probe_points=probe_points,
    length_units=length_units,
)

device.make_mesh(max_edge_length=xi / 2, smooth=100)

options = tdgl.SolverOptions(
    # Allow some time to equilibrate before saving data.
    skip_time=100,
    solve_time=150,
    output_file=os.path.join(tempdir.name, "weak-link-zero-field.h5"),
    field_units = "mT",
    current_units="uA",
    save_every=100,
)
# If you do not provide an applied_vector_potential, tdgl defaults to zero applied field.
zero_field_solution = tdgl.solve(
    device,
    options,
    # terminal_currents must satisfy current conservation, i.e.,
    # sum(terminal_currents.values()) == 0.
    terminal_currents=dict(source=12, drain=-12),
)
assert zero_field_solution is not None
s = zero_field_solution
current = s.current_through_path(np.array([np.linspace(-2.5, 2.5, 401), np.full(401, 2.)]).T).to('uA').magnitude
assert abs(abs(current) - 12) / 12 < .03, current
assert np.isfinite(s.dynamics.voltage()).all()
assert s.dynamics.time[-1] >= 150
report = dict(measured_current_uA=float(current), target_current_uA=12, tolerance_relative=.03, mean_voltage_V0=float(s.dynamics.mean_voltage()), final_time=float(s.dynamics.time[-1]), runtime_s=time.perf_counter()-start, peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, tdgl=tdgl.__version__)
(out/'verification.json').write_text(json.dumps(report, indent=2))
np.savez_compressed(out/'trace.npz', time=s.dynamics.time, dt=s.dynamics.dt, voltage=s.dynamics.voltage())
print(report)
