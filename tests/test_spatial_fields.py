import importlib.util
from pathlib import Path

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location('spatial', Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction/inspect_spatial.py')
spatial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spatial)
SITES = np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.]])
TRIANGLES = np.array([[0, 1, 2], [0, 2, 3]])


def test_winding_and_resolved_gauge():
    z = SITES[:, 0]-.2+1j*(SITES[:, 1]-.1)
    for psi, sign in ((z, 1), (z.conj(), -1)):
        q, valid, _ = spatial.winding(psi, TRIANGLES)
        assert valid.all() and q.sum() == sign
        gauge = np.exp(1j*(.01*SITES[:, 0]+.02*SITES[:, 1]))
        np.testing.assert_array_equal(spatial.winding(psi*gauge, TRIANGLES)[0], q)
    assert not spatial.winding(np.exp(1j*.1*SITES[:, 0]), TRIANGLES)[0].any()
    assert not spatial.winding(np.ones(4), TRIANGLES)[0].any()
    psi = np.ones(4, dtype=complex)
    psi[0] = 0
    _, valid, near_branch = spatial.winding(psi, TRIANGLES)
    assert not valid.any() and near_branch is None


def test_gradient_and_orientation():
    np.testing.assert_allclose(spatial.gradient(SITES, TRIANGLES, 2*SITES[:, 0]-3*SITES[:, 1]+4), [[2, -3]]*2)
    _, areas = spatial.geometry(SITES, TRIANGLES)
    np.testing.assert_allclose(areas, 2)
    with pytest.raises(ValueError):
        spatial.geometry(SITES, TRIANGLES[:, ::-1])


def test_regular_and_stale_final_timestamp():
    raw = {'time': np.array([.1, .2, .3]), 'voltage_V0': np.array([1., 2., 3.])}
    assert spatial.frame_time(2, .2, 2., raw, False) == (.2, 1, 0.)
    assert spatial.frame_time(2, .2, 3., raw, True) == (.3, 2, 0.)
    with pytest.raises(ValueError):
        spatial.frame_time(2, .2, 3., raw, False)
