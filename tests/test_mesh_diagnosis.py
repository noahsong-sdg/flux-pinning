from pathlib import Path
import sys
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from diagnose_mesh import curves,direct,events,paired_samples


def test_paired_sample_count_includes_final_partial_stride():
    assert paired_samples(3000,6000,604)==480
    assert paired_samples(3000,6000,600)==480
    assert paired_samples(3000,4500,1180)==64


def test_chunked_errors_match_direct_with_drift_and_many_columns():
    rng=np.random.default_rng(402)
    x=rng.normal(size=(300,71))+np.linspace(0,2,300)[:,None]
    lags=np.arange(1,251)
    expected=[np.sqrt(np.mean((x[p:]-x[:-p])**2)/(2*np.mean((x-x.mean(axis=0))**2))) for p in lags]
    np.testing.assert_allclose(curves(x,lags),expected,rtol=0,atol=1e-12)
    with pytest.raises(ValueError):curves(np.ones((300,2)),lags)
    with pytest.raises(ValueError):curves(x,np.array([300]))


def test_outside_range_period_not_drift_is_detectable():
    t=np.arange(0,12000,5.)
    x=np.c_[np.sin(2*np.pi*t/625),np.cos(2*np.pi*t/625)]
    lags=np.arange(40,1201,5)
    score=curves(x[(t>=3000)&(t<6000)],lags//5)
    assert lags[np.argmin(score)]==625
    result=direct(t,dict(density=x,field=x,voltage=x),3000,6000,625,5)
    assert max(result.values())<1e-6
    assert 3000/625<5  # Diagnostic success cannot waive the frozen cycle count.


def test_phase_alignment_recovers_variable_cycle_timing_only():
    t=np.arange(0,12000,5.)
    edges=np.array([0,600,1220,1800,2430,3010,3630,4210,4840,5420,6050,6650,7280,7870,8490,9100,9710,10340,10920,11550,12150])
    angle=2*np.pi*np.interp(t,edges,np.arange(len(edges)))
    x=np.c_[np.sin(angle),np.cos(angle)]
    bins=np.interp(np.arange(12000)+.5,t,.03+.02*np.cos(angle))
    result=events(bins,dict(density=x,field=x,voltage=x),t,300)
    assert len(result['intervals'])>8 and np.ptp(result['intervals'])>30
    assert max(r['errors']['field'] for r in result['adjacent_phase_errors'])<.02


def test_alternating_subevents_require_same_parity_comparison():
    t=np.arange(0,12001,5.)
    angle=2*np.pi*t/600
    vector=np.c_[np.sin(angle),np.cos(angle)]
    bins=.03+.02*np.cos(2*np.pi*(np.arange(12000)+.5)/300)
    result=events(bins,dict(density=vector,field=vector,voltage=vector),t,200)
    assert min(r['errors']['field'] for r in result['adjacent_phase_errors'])>1
    assert all(max(r['errors']['field'] for r in parity['comparisons'])<.01
               for parity in result['same_parity'])
