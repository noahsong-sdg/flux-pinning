"""Configuration -> geometry -> TDGL; all lengths passed to pyTDGL are um."""
from dataclasses import dataclass, field
import numpy as np
import tdgl
from tdgl.geometry import box


@dataclass
class Config:
    xi_um: float = 0.1
    lambda_over_xi: float = 4.0
    thickness_over_xi: float = 0.1
    conductivity_S_per_um: float = 1.0
    length_xi: float = 32.0
    width_xi: float = 16.0
    field_Bc2: float = 0.1
    gamma: float = 1.0
    mesh_edge_xi: float = 0.5
    skip_time: float = 200.0
    solve_time: float = 200.0
    dt_max: float = 0.1
    threshold_V0: float = 0.02
    currents_Jdp: list[float] = field(default_factory=lambda: [0, .2, .4, .6, .8])
    max_wall_seconds: int = 600
    defects_xi: list[list[float]] = field(default_factory=list)

    def __post_init__(self):
        if type(self.max_wall_seconds) is not int or self.max_wall_seconds <= 0:
            raise ValueError('max_wall_seconds must be a positive integer.')
        positive = (self.xi_um, self.lambda_over_xi, self.thickness_over_xi,
                    self.conductivity_S_per_um, self.length_xi, self.width_xi,
                    self.mesh_edge_xi, self.solve_time, self.dt_max,
                    self.threshold_V0, self.max_wall_seconds)
        if not all(np.isfinite(x) and x > 0 for x in positive):
            raise ValueError('Physical scales, mesh, duration and threshold must be positive.')
        if not np.isfinite([self.skip_time, self.field_Bc2, self.gamma]).all():
            raise ValueError('Nonfinite solver parameter.')
        if self.skip_time < 0 or self.gamma < 0 or self.dt_max < 1e-6:
            raise ValueError('Invalid relaxation or timestep parameter.')
        if self.thickness_over_xi >= min(1, self.lambda_over_xi):
            raise ValueError('This model requires d < xi and d < lambda.')
        js = np.asarray(self.currents_Jdp)
        if js.ndim != 1 or len(js) < 2 or not np.isfinite(js).all() or js[0] != 0 or np.any(np.diff(js) <= 0):
            raise ValueError('Sweep must start at zero and strictly increase.')
        for x, y, r in self.defects_xi:
            if not np.isfinite([x, y, r]).all() or r <= 0:
                raise ValueError('Defects require finite coordinates and positive radius.')
            if abs(x) + r >= self.length_xi / 2 or abs(y) + r >= self.width_xi / 2:
                raise ValueError('Defects must be strictly inside the film.')


def make_device(c: Config):
    xi = c.xi_um
    length, width = c.length_xi * xi, c.width_xi * xi
    layer = tdgl.Layer(coherence_length=xi, london_lambda=c.lambda_over_xi * xi,
                       thickness=c.thickness_over_xi * xi, gamma=c.gamma, u=5.79,
                       conductivity=c.conductivity_S_per_um)
    film = tdgl.Polygon('film', points=box(length, width)).resample(401)
    source = tdgl.Polygon('source', points=box(length / 100, 1.1 * width)).translate(dx=-length / 2)
    drain = source.scale(xfact=-1).set_name('drain')
    device = tdgl.Device('film', layer=layer, film=film, terminals=[source, drain],
                         probe_points=[(-length / 4, 0), (length / 4, 0)], length_units='um')
    device.make_mesh(max_edge_length=c.mesh_edge_xi * xi, smooth=0)
    return device


def scales(c: Config, device):
    # The covariant time derivative fixes V0*tau0 = Phi0/(2*pi).
    # Stock pyTDGL 0.9.0 violates this identity by four; fail before solving.
    u = tdgl.ureg
    phase_scale = u('Phi_0') / (2 * np.pi)
    voltage_ratio = (device.V0() * device.tau0() / phase_scale).to('').magnitude
    natural_K0 = phase_scale * device.thickness / (
        u('mu_0') * device.london_lambda**2 * device.coherence_length)
    current_ratio = (device.K0 / natural_K0).to('').magnitude
    if not np.allclose([voltage_ratio, current_ratio], 1., rtol=1e-10, atol=0):
        raise RuntimeError(
            'Inconsistent pyTDGL current/voltage normalization. Apply the reviewed '
            'benchmarks/physics-validation/apply_solver_patch.py in the isolated '
            'environment before running; do not rescale saved scores silently.')
    # Paper's explicit normalization; do not assume another code's J0 convention.
    jdp = u('Phi_0') / (3 * np.sqrt(3) * np.pi * u('mu_0')
                        * device.london_lambda**2 * device.coherence_length)
    idp = jdp * (c.width_xi * c.xi_um * tdgl.ureg.um) * device.thickness
    return dict(Jdp_A_per_m2=float(jdp.to('A/m**2').magnitude),
                Idp_uA=float(idp.to('uA').magnitude),
                B_mT=float((c.field_Bc2 * device.Bc2).to('mT').magnitude),
                V0_uV=float(device.V0().to('uV').magnitude),
                tau0_ps=float(device.tau0().to('ps').magnitude))


def epsilon_function(c: Config):
    def epsilon(r):
        xy = np.asarray(r) / c.xi_um
        value = np.ones(xy.shape[:-1])
        for x, y, radius in c.defects_xi:
            value = np.where(np.sum((xy - [x, y]) ** 2, axis=-1) <= radius ** 2, -1., value)
        return value
    return epsilon
