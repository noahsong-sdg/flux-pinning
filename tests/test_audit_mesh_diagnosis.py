"""Known signals only; these tests never invoke TDGL."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from audit_mesh_diagnosis import errors, sample, hysteresis_events, aligned_errors


def test_direct_error_matches_known_period_and_half_period():
    t = np.arange(1200.)
    x = np.column_stack((np.sin(2*np.pi*t/100),np.cos(2*np.pi*t/100)))
    assert errors(x,100) < 1e-13
    assert abs(errors(x,50)-np.sqrt(2)) < 1e-13
    with pytest.raises(AssertionError):
        errors(np.zeros((100,2)),10)


def test_interpolation_is_linear_and_forbids_extrapolation():
    t = np.arange(0,11,2.)
    x = np.column_stack((2*t+1,-3*t))
    q = np.arange(1,10.)
    assert np.array_equal(sample(t,x,q),np.column_stack((2*q+1,-3*q)))
    with pytest.raises(AssertionError):
        sample(t,x,np.array([-1.,1.]))


def test_hysteresis_does_not_split_a_multi_peak_burst():
    v = np.array([0.,.02,.06,.03,.06,.02,.005,.02,.06,0.])
    assert np.allclose(hysteresis_events(v,.04),[1.5,7.5])


def test_phase_aligned_identical_cycles_have_zero_error():
    t = np.arange(401.)
    x = np.sin(2*np.pi*t/100)[:,None]
    result = aligned_errors({'field':np.c_[x,2*x]},np.array([0.,100.,200.,300.]))
    assert max(result['field']) < 1e-13
