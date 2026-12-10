import numpy as np
import pytest
from flux_pinning.analysis import summarize_trace, critical_bracket
from flux_pinning.physics import Config, epsilon_function


def test_time_weighting_not_sample_mean():
    dt = np.array([.1, .1, .1, .1, .6, .6, .6, .6])
    t = np.cumsum(dt)
    v = np.arange(8.)
    result = summarize_trace(t, dt, v, 2.8)
    assert result['mean_V0'] == pytest.approx(np.average(v, weights=dt))
    assert result['mean_V0'] != pytest.approx(v.mean())


@pytest.mark.parametrize('bad', [np.nan, np.inf])
def test_invalid_voltage_is_not_score(bad):
    with pytest.raises(ValueError):
        critical_bracket([0, .1, .2], [0, bad, .1], .02)


def test_incomplete_trace():
    with pytest.raises(ValueError, match='Incomplete'):
        summarize_trace(np.arange(1., 5.), np.ones(4), np.zeros(4), 200)


def test_bracket_and_censoring():
    r = critical_bracket([0, .1, .2], [0, .01, .03], .02)
    assert r['lower'] == .1 and r['upper'] == .2
    assert critical_bracket([0, 1], [0, 0], .02)['status'] == 'above_range'
    assert critical_bracket([0, 1], [.03, .04], .02)['status'] == 'below_range'
    assert critical_bracket([0, 1, 2], [0, .03, .01], .02)['status'] == 'nonmonotone_crossing'


def test_metallic_inclusion_not_hole():
    eps = epsilon_function(Config(defects_xi=[[0, 0, 1]]))
    assert np.array_equal(eps(np.array([[0, 0], [.2, 0]])), [-1, 1])


@pytest.mark.parametrize('kwargs', [dict(currents_Jdp=[.1, .2]), dict(mesh_edge_xi=0),
    dict(thickness_over_xi=1), dict(defects_xi=[[16, 0, 1]]), dict(skip_time=-1)])
def test_config_domain(kwargs):
    with pytest.raises(ValueError):
        Config(**kwargs)


def test_paper_depairing_formula_and_cross_section():
    from types import SimpleNamespace
    import tdgl
    from scipy.constants import h, e, mu_0
    from flux_pinning.physics import scales
    c = Config()
    u = tdgl.ureg
    d = SimpleNamespace(london_lambda=.4*u.um, coherence_length=.1*u.um,
        thickness=.01*u.um, Bc2=32.91059784754534*u.mT,
        tau0=lambda: .2010619298031361*u.ps)
    d.V0 = lambda: u('Phi_0') / (2*np.pi*d.tau0())
    d.K0 = u('Phi_0')*d.thickness / (
        2*np.pi*u('mu_0')*d.london_lambda**2*d.coherence_length)
    s = scales(c, d)
    expected = h / (6*np.sqrt(3)*np.pi*e*mu_0*(.4e-6)**2*.1e-6)
    assert s['Jdp_A_per_m2'] == pytest.approx(expected, rel=1e-8)
    assert s['Idp_uA'] == pytest.approx(expected*1.6e-6*.01e-6*1e6, rel=1e-8)
    assert s['Idp_uA'] == pytest.approx(100.8031309, rel=1e-7)

    # Reject both the original backend and a cosmetic voltage-only correction.
    d.K0 *= 4
    with pytest.raises(RuntimeError, match='normalization'):
        scales(c, d)
    d.K0 /= 4
    natural_voltage = d.V0()
    d.V0 = lambda: 4*natural_voltage
    with pytest.raises(RuntimeError, match='normalization'):
        scales(c, d)


def test_mesh_units_and_probe_placement():
    from flux_pinning.physics import make_device
    c = Config()
    d = make_device(c)
    assert d.edge_lengths.max() <= c.mesh_edge_xi * c.xi_um
    assert d.edge_lengths.max() == pytest.approx(d.mesh.edge_mesh.edge_lengths.max()*c.xi_um)
    actual = d.points[d.probe_point_indices]
    assert np.max(np.linalg.norm(actual - np.array([[-.8, 0], [.8, 0]]), axis=1)) < .05
