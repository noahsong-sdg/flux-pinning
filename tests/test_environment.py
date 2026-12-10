from pathlib import Path
import numpy as np
import pytest
from flux_pinning.environment import FluxPinningEnv
from flux_pinning.physics import Config
from flux_pinning.sweep import PROTOCOL


def fake(c, out):
    return {'status': 'complete', 'protocol': PROTOCOL, 'crossing_block_consistent': True, 'thresholds': {'0.02': {
        'status': 'bracketed', 'lower': .3, 'upper': .4}}}


def test_toggle_reset_horizon_and_budget(tmp_path):
    seen = []
    def evaluator(c, out):
        seen.append(c.defects_xi)
        return fake(c, out)
    env = FluxPinningEnv(Config(), tmp_path, horizon=2, evaluator=evaluator)
    obs, _ = env.reset(seed=1)
    assert env.observation_space.contains(obs)
    obs, reward, terminated, truncated, info = env.step(0)
    assert reward == .3 and not terminated and not truncated
    assert obs['occupied'][0] == 1
    assert seen[0] == [[-9., -4., 1.]]
    assert info['physics_evaluations'] == 5
    assert env.step(0)[3]
    assert seen[1] == []
    with pytest.raises(RuntimeError): env.step(0)
    assert not env.reset()[0]['occupied'].any()


@pytest.mark.parametrize('result', [None, {'status': 'failed'},
    {'status': 'complete', 'thresholds': {'0.02': {'status': 'above_range'}}}])
def test_failure_never_becomes_reward(tmp_path, result):
    def fail(c, out):
        if result is None: raise TimeoutError('budget')
        return result
    env = FluxPinningEnv(Config(), tmp_path, evaluator=fail)
    env.reset()
    with pytest.raises((RuntimeError, TimeoutError)): env.step(0)
    assert not env.occupied.any()
    with pytest.raises(RuntimeError): env.step(0)


def test_stale_saved_result_rejected(tmp_path):
    stale = fake(None, None)
    stale.pop('protocol')  # pre-correction persisted summary must not earn reward
    env = FluxPinningEnv(Config(), tmp_path, evaluator=lambda c, p: stale)
    env.reset()
    with pytest.raises(RuntimeError, match='stale'): env.step(0)


def test_previous_voltage_protocol_rejected(tmp_path):
    stale = fake(None, None)
    stale['protocol'] = 'paper-jdp-v1-independent-start'
    env = FluxPinningEnv(Config(), tmp_path, evaluator=lambda c, p: stale)
    env.reset()
    with pytest.raises(RuntimeError, match='stale'):
        env.step(0)
    assert not env.occupied.any()


def test_bad_backend_units_fail_before_solving(tmp_path, monkeypatch):
    import json
    import tdgl
    from flux_pinning.sweep import run
    original = tdgl.Device.V0
    monkeypatch.setattr(tdgl.Device, 'V0', lambda self: 4*original(self))
    def unexpected_solve(*args, **kwargs):
        pytest.fail('A backend with inconsistent units must not run a solve')
    monkeypatch.setattr(tdgl, 'solve', unexpected_solve)
    out = tmp_path / 'invalid-units'
    with pytest.raises(RuntimeError, match='normalization'):
        run(Config(length_xi=8, width_xi=4, mesh_edge_xi=1), out)
    assert json.loads((out / 'failure.json').read_text())['completed_points'] == 0
    assert not (out / 'summary.json').exists()


def test_unsettled_crossing_rejected(tmp_path):
    result = fake(None, None)
    result['crossing_block_consistent'] = False
    env = FluxPinningEnv(Config(), tmp_path, evaluator=lambda c, p: result)
    env.reset()
    with pytest.raises(RuntimeError, match='Time blocks'): env.step(0)


def test_gym_contract(tmp_path):
    from gymnasium.utils.env_checker import check_env
    env = FluxPinningEnv(Config(), tmp_path, evaluator=fake)
    # Output paths intentionally differ on every evaluation; check the public API
    # without asserting that audit metadata is identical across reruns.
    from gymnasium.utils.passive_env_checker import env_reset_passive_checker, env_step_passive_checker
    env_reset_passive_checker(env)
    env_step_passive_checker(env, 1)
