"""Manufactured truth, flux conventions and eligibility before saved-mesh runs."""
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).parents[1]/'benchmarks/analytical-transport'))
import transport as study


def triangle():
    points=np.array([[0.,0.],[1.,0.],[0.,1.]])
    return dict(sites=points,elements=np.array([[0,1,2]]),
        cell_areas=np.array([.25,.125,.125]),dual_edge_lengths=np.array([.5,.5,.1]))


def test_outward_normals_and_boundary_integration_on_actual_polygon():
    m=study.mesh(triangle())
    em=m.edge_mesh
    lengths=em.edge_lengths[em.boundary_edge_indices]
    np.testing.assert_allclose(np.sum(lengths[:,None]*m.normals,axis=0),[0,0],atol=1e-14)
    for case in ('constant','linear','harmonic_cubic'):
        assert abs(np.sum(lengths*study.flux(m,case)))<1e-14
    f=study.truth(m.sites,'quadratic')[2]
    assert np.sum(lengths*study.flux(m,'quadratic'))==pytest.approx(.5*f)


def test_all_analytic_gradients_against_centered_differences():
    points=np.array([[2.,-4.],[-1.,6.]])
    for case in study.CASES:
        _,gradient,_=study.truth(points,case)
        for axis in (0,1):
            step=np.zeros_like(points); step[:,axis]=1e-3
            finite=(study.truth(points+step,case)[0]-study.truth(points-step,case)[0])/.002
            np.testing.assert_allclose(gradient[:,axis],finite,rtol=1e-8,atol=1e-12)


def test_gradient_orientation_and_constant_zero_drop():
    m=study.mesh(triangle())
    u,_=study.solve(m,'constant')
    np.testing.assert_allclose(u,.03,atol=1e-14)
    exact,gradient,_=study.truth(m.sites,'linear')
    em=m.edge_mesh
    expected=np.sum(gradient[em.edges[:,0]]*em.directions,axis=1)/em.edge_lengths
    np.testing.assert_allclose(study.operators.build_gradient(m)@exact,expected,atol=1e-15)


def test_neumann_solution_independent_of_changed_mass_not_changed_rhs():
    data=triangle()
    original=study.mesh(data)
    changed=study.mesh(data,np.array([.1,.2,.3]))
    for case in ('constant','linear','harmonic_cubic'):
        a,_=study.solve(original,case)
        b,_=study.solve(changed,case)
        np.testing.assert_allclose(a,b,rtol=1e-11,atol=1e-12)


def test_lumped_area_partitions_triangle():
    areas=study.lumped_areas(triangle())
    np.testing.assert_allclose(areas,np.ones(3)/6)
    assert areas.sum()==pytest.approx(.5)


def test_errors_are_not_hidden_by_relative_zero_rhs_or_missing_case():
    from scipy.sparse import eye
    assert study.backward_error(eye(2),np.zeros(2),np.zeros(2),np.ones(2))==0
    assert study.backward_error(eye(2),np.array([1.,0]),np.zeros(2),np.ones(2))==1
    values=dict(probe_error=.00011,max_node_error=0.,full_backward_error=0.,
        system_backward_error=0.,mass_ablation_max_difference=0.,neumann_flux_imbalance=0.)
    assert not study.checks('harmonic_cubic',values)['probe']
    with pytest.raises(ValueError): study.truth(np.zeros((2,2)),'missing')


def test_invalid_and_nonmanifold_saved_mesh_rejected():
    data=triangle()
    data['cell_areas'][0]=float('nan')
    with pytest.raises(ValueError,match='Invalid mesh'): study.mesh(data)
    data=triangle(); data['elements']=np.tile(data['elements'],(3,1))
    with pytest.raises(ValueError,match='Nonmanifold'): study.mesh(data)
