"""Independent decision regressions; no TDGL or saved outcome measurement."""
import importlib.util
from pathlib import Path

import pytest
import h5py
import numpy as np

spec = importlib.util.spec_from_file_location('pilot_reader', Path(__file__).parents[1]/'benchmarks/edge-bulk-pilot/audit_pilot.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def rows(values=None):
    values = values or {'clean': .003, 'bulk': .002, 'edge': .001}
    return [dict(metadata=dict(index=i, recipe=name, control=control, mesh_edge_um=edge, dt_max=cap),
        raw=dict(field_proxy={k: values[name] for k in reader.WINDOWS}, dt_max=cap))
        for i, (name, control, edge, cap) in enumerate(reader.ARMS)]


def test_controlled_positive_contrast_and_normalization():
    result = reader.summarize(rows())
    assert result['numerical_qualification'] == 'passed' and result['direction'] == 'edge_lower'
    assert result['contrasts']['reference'] == .001
    assert result['clean_normalized_reductions']['reference']['bulk'] == pytest.approx(1/3)


def test_time_cap_inactive_is_not_validated():
    data = rows(); data[1]['raw']['dt_max'] = .0015
    result = reader.summarize(data)
    assert result['numerical_qualification'] == 'inconclusive' and result['direction'] == 'unresolved'


def test_numerical_failure_cannot_resolve_even_consistent_direction():
    data = rows(); data[3]['raw']['field_proxy']['500:800'] += reader.TOL*2
    result = reader.summarize(data)
    assert result['numerical_qualification'] == 'failed' and result['direction'] == 'unresolved'


def test_small_effect_is_unresolved_with_passing_numerical_controls():
    data = rows({'clean': .003, 'bulk': .00101, 'edge': .001})
    data[5]['raw']['field_proxy']['500:800'] += .000008
    result = reader.summarize(data)
    assert result['numerical_qualification'] == 'passed' and result['direction'] == 'unresolved'


def test_zero_and_negative_clean_do_not_generate_percent_improvements():
    assert reader.reduction(1e-6, -1) is None
    assert reader.reduction(-.1, -.2) is None
    assert reader.reduction(.1, -.1) == 2


def test_stale_order_or_metadata_is_rejected():
    data = rows(); data[3]['metadata']['mesh_edge_um'] = .25
    with pytest.raises(AssertionError): reader.summarize(data)


def test_nonfinite_raw_value_rejected():
    data = rows(); data[2]['raw']['field_proxy']['500:800'] = float('nan')
    with pytest.raises(AssertionError): reader.summarize(data)


@pytest.mark.parametrize('altered', ['areas', 'edge_mesh/dual_edge_lengths'])
def test_mesh_identity_rejects_stale_fv_measures_despite_same_vertices(tmp_path, monkeypatch, altered):
    monkeypatch.setattr(reader, 'GEOMETRY', tmp_path)
    arrays = dict(sites=np.array([[0., 0.], [1., 0.], [0., 1.]]), elements=np.array([[0, 1, 2]]),
        cell_areas=np.array([.1, .2, .2]), dual_edge_lengths=np.ones(3),
        voronoi_polygons_flat=np.zeros((3, 2)), voronoi_split_indices=np.array([1, 2]))
    np.savez(tmp_path/'w8-edge0.25.npz', **arrays)
    with h5py.File(tmp_path/'mesh.h5', 'w') as mesh:
        mapping = {'sites': 'sites', 'elements': 'elements', 'areas': 'cell_areas',
            'edge_mesh/dual_edge_lengths': 'dual_edge_lengths',
            'voronoi_polygons_flat': 'voronoi_polygons_flat', 'voronoi_split_indices': 'voronoi_split_indices'}
        for raw, key in mapping.items(): mesh.create_dataset(raw, data=arrays[key])
        assert reader.mesh_identity(mesh, .25)['sites_sha256']
        mesh[altered][0] += .01
        with pytest.raises(AssertionError): reader.mesh_identity(mesh, .25)


def test_corrupt_or_missing_frozen_source_is_rejected(tmp_path):
    import json
    path = tmp_path/'source.py'; path.write_text('original')
    manifest = tmp_path/'manifest.json'
    manifest.write_text(json.dumps({'sha256': {'source.py': reader.sha(path)}}))
    reader.verify_manifest(manifest, tmp_path)
    path.write_text('stale')
    with pytest.raises(AssertionError): reader.verify_manifest(manifest, tmp_path)
    path.unlink()
    with pytest.raises(FileNotFoundError): reader.verify_manifest(manifest, tmp_path)
