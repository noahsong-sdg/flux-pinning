from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from audit_modulation import eligible,summaries,compare


def test_ineligible_stale_raw_cannot_create_score():
    guard=dict(status='complete',child_exit_code=0,utc_elapsed_s=100)
    host=dict(eligible=True,elapsed_s=101,observed_sleep=False,on_ac_power=True)
    assert eligible(dict(status='complete'),guard,host)
    assert not eligible(dict(status='failed',raw_retained=True),guard,host)
    assert not eligible(dict(status='complete'),dict(guard,utc_elapsed_s=3500),host)
    assert not eligible(dict(status='complete'),dict(guard,child_exit_code=1),host)
    assert not eligible(dict(status='complete'),guard,dict(host,observed_sleep=True))
    assert not eligible(dict(status='complete'),guard,dict(host,elapsed_s=3600))
    assert not eligible(dict(status='complete'),guard,dict(host,on_ac_power=False))


def test_independent_block_and_cross_metrics_preserve_drift_and_phase():
    time=np.arange(0,12000,5.)
    x={'field':np.c_[np.sin(2*np.pi*time/600),np.cos(2*np.pi*time/600)]}
    y={'field':-x['field']+np.array([.2,-.1])}
    rows=summaries(x,np.full(12000,.123))
    for row in rows.values():
        assert row['voltage_mean']==pytest.approx(.123)
        assert row['activity']['field']==pytest.approx(np.sqrt(.5))
        np.testing.assert_allclose(row['mean_vectors']['field'],0,atol=1e-14)
    for row in compare(x,y).values():
        assert row['field']['pointwise_rms']==pytest.approx(np.sqrt(2.025))
        assert row['field']['mean_pattern_rms']==pytest.approx(np.sqrt(.025))
