import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).parents[1]/'benchmarks/edge-transfer/audit_edge_transfer.py'
SPEC = importlib.util.spec_from_file_location('edge_reader', PATH)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


def rows():
    result = []
    for i, (width, name, edge) in enumerate(reader.ARMS):
        field = {'clean': .002, 'bulk': .001, 'edge': .0015}[name]
        result.append(dict(metadata=dict(index=i, width_um=width, recipe=name, mesh_edge_um=edge),
            raw=dict(field_proxy={key: field for key in reader.WINDOWS}, probe_span_um=12.8)))
    return result


def test_recipes_match_counts_budget_and_side_edge_clearance():
    for width in (8, 16):
        bulk, edge = (reader.recipe(width, name) for name in ('bulk', 'edge'))
        assert len(bulk) == len(edge) == width/4
        assert len(edge)/(width*16) == .015625
        assert [pin[2] for pin in bulk] == [pin[2] for pin in edge]
        assert all(width/2-abs(pin[1]) == 1 for pin in edge)
        assert all(abs(pin[1])+.5 < width/2 and abs(pin[2])+.5 < 8 for pin in bulk+edge)
        assert reader.recipe(width, 'clean') == []


@pytest.mark.parametrize('clean', [-1., 0., 1e-7, 1e-6])
def test_invalid_clean_normalization_remains_absent(clean):
    assert reader.normalized_reduction(clean, .01) is None


def test_signed_reductions_are_not_clipped():
    assert reader.normalized_reduction(.01, .02) == -1
    assert reader.normalized_reduction(.01, -.01) == 2
    with pytest.raises(AssertionError): reader.normalized_reduction(np.nan, .01)


def test_descriptive_report_preserves_exact_absolute_contrasts():
    report = reader.summarize(rows())
    assert all(check['passed'] for check in report['mesh_controls'])
    assert len(report['mesh_controls']) == 2
    for item in report['contrasts']:
        primary = item['windows']['500:800']
        assert primary['edge_minus_bulk'] == pytest.approx(.0005)
        assert primary['bulk_reduction'] == pytest.approx(.5)
        assert primary['edge_reduction'] == pytest.approx(.25)
    assert 'passed' not in report  # Local controls cannot qualify all recipe rankings.


@pytest.mark.parametrize('change', ['missing', 'stale_arm', 'nonfinite'])
def test_partial_stale_or_nonfinite_data_never_get_complete_summary(change):
    data = rows()
    if change == 'missing': data.pop()
    elif change == 'stale_arm': data[0]['metadata']['width_um'] = 16
    else: data[0]['raw']['field_proxy']['500:800'] = np.nan
    with pytest.raises(AssertionError): reader.summarize(data)


def test_mesh_failures_remain_local_and_descriptive():
    data = rows()
    data[3]['raw']['field_proxy']['500:800'] += .001
    report = reader.summarize(data)
    assert not report['mesh_controls'][0]['passed'] and report['mesh_controls'][1]['passed']
    assert len(report['contrasts']) == 2


def test_mesh_tolerance_is_frozen_nominal_span_not_data_dependent():
    data = rows()
    data[3]['raw']['probe_span_um'] = 10
    report = reader.summarize(data)
    assert report['tolerance'] == .005/12.8
    assert all(check['tolerance'] == .005/12.8 for check in report['mesh_controls'])


def test_saved_math_comparison_accepts_only_roundoff_not_changed_flags_or_structure():
    reader.compare({'mean': [.002, None], 'good': True}, {'mean': [.002+1e-14, None], 'good': True})
    with pytest.raises(AssertionError): reader.compare({'good': True}, {'good': False})
    with pytest.raises(AssertionError): reader.compare({'mean': .002}, {'mean': .003})
    with pytest.raises(AssertionError): reader.compare({'mean': None}, {'mean': 0})
    with pytest.raises(AssertionError): reader.compare({'mean': .002}, {'mean': .002, 'stale': 1})


def test_applied_field_calibration_and_gauge_recentering():
    centers = np.array([[-8., -16.], [8., 16.], [0., 0.]])
    expected = reader.expected_applied_potential(centers)
    # B=.1mT and xi=.5um give B/Bc2≈.07596337; corner |Ax|≈.607707.
    assert expected[0, 0] == pytest.approx(.607706979, rel=1e-8)
    assert expected[0, 1] == pytest.approx(-.3038534895, rel=1e-8)
    np.testing.assert_allclose(expected[2], [0, 0], atol=1e-15)
    np.testing.assert_allclose(reader.expected_applied_potential(centers+[3., 2.]), expected)
    with pytest.raises(AssertionError): reader.expected_applied_potential([[np.nan, 0]])


def square_mesh():
    polygons = [np.array([[0,0],[.5,0],[.5,.5],[0,.5]]),
        np.array([[.5,0],[1,0],[1,.5],[.5,.5]]),
        np.array([[.5,.5],[1,.5],[1,1],[.5,1]]),
        np.array([[0,.5],[.5,.5],[.5,1],[0,1]])]
    return {'sites': np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]]),
        'elements': np.array([[0,1,2],[0,2,3]]), 'areas': np.full(4,.25),
        'edge_mesh/dual_edge_lengths': np.array([.1,.2]),
        'voronoi_polygons_flat': np.concatenate(polygons), 'voronoi_split_indices': np.array([4,8,12])}


def test_mesh_partition_checks_raw_cell_and_triangle_geometry():
    report = reader.mesh_quality(square_mesh())
    assert report['cell_area_sum'] == report['triangle_area_sum'] == 1
    assert report['polygon_area_max_difference'] == 0


@pytest.mark.parametrize('failure', ['nonpartition', 'cancelled_errors', 'negative_dual', 'nonfinite'])
def test_invalid_mesh_cannot_be_hidden_by_positive_or_matching_total_arrays(failure):
    mesh = square_mesh()
    if failure == 'nonpartition': mesh['areas'][0] += .001
    elif failure == 'cancelled_errors': mesh['areas'] += [.001,-.001,0,0]
    elif failure == 'negative_dual': mesh['edge_mesh/dual_edge_lengths'][0] = -.1
    else: mesh['areas'][0] = np.nan
    with pytest.raises(AssertionError): reader.mesh_quality(mesh)
