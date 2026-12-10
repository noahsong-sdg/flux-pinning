import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).parents[1]/'benchmarks/analytical-transport/check_report.py'
SPEC = importlib.util.spec_from_file_location('transport_reader', PATH)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


@pytest.mark.parametrize('case', reader.CASES)
def test_manufactured_gradients_and_sources_are_analytic(case):
    points = np.array([[-4.,-8.], [3.,5.], [1.,-2.]])
    potential, gradient, forcing = reader.analytical(points, case)
    h = 1e-3
    laplacian = np.zeros(len(points))
    for axis in (0, 1):
        offset = np.zeros_like(points); offset[:, axis] = h
        plus = reader.analytical(points+offset, case)[0]
        minus = reader.analytical(points-offset, case)[0]
        np.testing.assert_allclose((plus-minus)/(2*h), gradient[:, axis], atol=1e-12)
        laplacian += (plus+minus-2*potential)/h**2
    np.testing.assert_allclose(laplacian, forcing, atol=1e-10)


def cartesian_fixture():
    sites = np.array([(x,y) for y in (-1.,0.,1.) for x in (-1.,0.,1.)])
    elements = np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4],
                         [3,4,7],[3,7,6],[4,5,8],[4,8,7]])
    edges = np.unique(np.sort(np.concatenate([elements[:,[0,1]], elements[:,[1,2]], elements[:,[2,0]]]),axis=1),axis=0)
    dual = []
    for a,b in sites[edges]:
        if np.all(a != b): dual.append(0.)
        elif (a[0] == b[0] and abs(a[0]) == 1) or (a[1] == b[1] and abs(a[1]) == 1): dual.append(.5)
        else: dual.append(1.)
    return sites, elements, np.array([.25,.5,.25,.5,1.,.5,.25,.5,.25]), np.array(dual)


@pytest.mark.parametrize('case', ['constant', 'linear', 'quadratic'])
def test_independent_transport_recovers_known_cartesian_potential(case):
    sites,elements,areas,dual = cartesian_fixture()
    solution, details = reader.solve_case(sites,elements,areas,dual,case)
    np.testing.assert_allclose(solution, details['exact'], atol=1e-14)
    if case != 'quadratic':
        flux = details['normal']*details['mesh']['boundary_lengths']
        assert abs(flux.sum()) < 1e-14


def test_neumann_normals_outward_and_mass_independence():
    sites,elements,areas,dual = cartesian_fixture()
    first, details = reader.solve_case(sites,elements,areas,dual,'linear')
    second, _ = reader.solve_case(sites,elements,areas*np.arange(1,10),dual,'linear')
    np.testing.assert_array_equal(first, second)
    boundary = details['mesh']['boundary']
    mids = sites[boundary].mean(axis=1)
    assert np.all((mids*details['mesh']['normals']).sum(axis=1) > 0)


def test_quadratic_source_is_not_manufactured_from_discrete_matrix():
    sites,elements,areas,dual = cartesian_fixture()
    wrong = areas.copy(); wrong[4] *= 2
    solution, details = reader.solve_case(sites,elements,wrong,dual,'quadratic')
    assert abs(solution[4]-details['exact'][4]) > 1e-6


def test_independent_divergence_identities_do_not_claim_continuum_accuracy():
    sites,elements,areas,dual = cartesian_fixture()
    lumped=reader.mass_from_triangles(sites,elements)
    result=reader.structural(sites,elements,areas,dual,lumped)
    assert set(result['checks'])=={'div_gradient_laplacian','weighted_column_sum','mass_weighted_divergence'}
    assert all(result['checks'].values())


def test_saved_record_hash_rejects_stale_corrupt_and_missing_versions(tmp_path):
    path=tmp_path/'results.json';path.write_text('{"completed":true}')
    digest=reader.sha(path)
    assert reader.sealed_json(path,digest)=={'completed':True}
    path.write_text('{"completed":false}')
    with pytest.raises(AssertionError): reader.sealed_json(path,digest)
    path.write_text('damaged')
    with pytest.raises(AssertionError): reader.sealed_json(path,digest)
    path.unlink()
    with pytest.raises(FileNotFoundError): reader.sealed_json(path,digest)
