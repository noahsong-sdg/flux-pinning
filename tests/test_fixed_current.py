import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

HERE = Path(__file__).parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location('fixed_current', HERE/'fixed_current_validation.py')
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def valid():
    return [dict(arm=arm, layout_index=i, mesh_edge_um=edge, dt_max=dt,
        means={f'{a}:{b}': .03 if i == 2 else .004 for a, b in module.WINDOWS})
        for arm, i, edge, dt in module.ARMS]


def test_all_controls_required_and_no_negative_voltage_reward():
    rows = valid()
    assert module.decide(rows)['passed']
    rows[1]['means']['500:800'] = -.04
    assert not module.decide(rows)['passed']


@pytest.mark.parametrize('change', ['missing', 'old_window', 'nonfinite', 'stale_arm'])
def test_invalid_or_stale_data_raises(change):
    rows = valid()
    if change == 'missing': rows.pop()
    elif change == 'old_window': rows[0]['means'] = {'100:400': .03}
    elif change == 'nonfinite': rows[0]['means']['500:800'] = np.nan
    else: rows[0]['dt_max'] = .2
    with pytest.raises(ValueError): module.decide(rows)


def test_duration_block_and_control_failures_distinct():
    rows = valid()
    rows[0]['means']['100:400'] = .04
    rows[2]['means']['500:800'] = .04
    rows[3]['means']['700:800'] = .03
    result = module.decide(rows)
    assert {'0_duration', '2_control', '3_blocks', '3_range'} <= set(result['failed'])


def test_exact_window_summarization_known_signal():
    means = module.summarize(np.ones(800), np.full(800, .03))
    assert all(abs(v-.03) < 1e-14 for v in means.values())


def test_original_prefix_includes_first_end_sample_beyond400():
    dt = np.array([99., 1.5, 299.6, 400.])
    voltage = np.array([0., 2., 4., 100.])
    assert module.source_prefix_mean(dt, voltage) == pytest.approx((1.5*2+299.6*4)/301.1)


def test_supervisor_reaps_child_after_monitor_error(tmp_path):
    import json
    import subprocess
    import time
    from utc_deadline import supervise
    children = []
    def spawn(command):
        children.append(subprocess.Popen(command))
        return children[-1]
    calls = 0
    def sleep(seconds):
        nonlocal calls
        calls += 1
        if calls == 1: raise RuntimeError('fixture storage cap')
        time.sleep(min(seconds, .005))
    path = tmp_path/'deadline.json'
    with pytest.raises(RuntimeError, match='storage cap'):
        supervise([sys.executable, '-c', 'import time; time.sleep(10)'], 5,
                  path, sleep=sleep, spawn=spawn, grace_seconds=.05)
    assert children[0].poll() is not None
    assert json.loads(path.read_text())['status'] == 'interrupted'
