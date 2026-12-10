import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).parents[1]/'benchmarks/paper-reproduction/optimizer_benchmark.py'
SPEC = importlib.util.spec_from_file_location('optimizer_benchmark', PATH)
benchmark = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(benchmark)


def test_complete_domain_known_truth_and_toggle_feasibility():
    assert len(benchmark.FEASIBLE) == 794
    assert [m for m in benchmark.FEASIBLE if benchmark.known_truth(m) == 1] == [15]
    for mask in benchmark.FEASIBLE:
        for action in benchmark.actions(mask):
            assert mask ^ (1 << int(action)) in benchmark.FEASIBLE
    assert len(benchmark.actions(15)) == 4  # additions masked, removals remain


def test_equal_budget_feasibility_best_curves_and_reproducibility():
    result = benchmark.run_benchmark(budget=20, seeds=(0, 1))
    repeated = benchmark.run_benchmark(budget=20, seeds=(0, 1))
    assert result['completed'] and result['total_evaluator_attempts'] == 120
    for row, repeat in zip(result['rows'], repeated['rows']):
        assert row['ledger'] == repeat['ledger']
        assert row['queries'] == row['evaluator_attempts'] == 20
        assert row['cache_hits'] == row['surrogate_calls'] == 0
        assert row['best_score'] == max(r['score'] for r in row['ledger'])
        best = [r['best_score'] for r in row['ledger']]
        assert best == sorted(best)
        assert all(r['mask'] in benchmark.FEASIBLE for r in row['ledger'])
        if row['method'] == 'ppo': assert row['ppo_updates'] == 2


def test_duplicate_queries_spend_budget_and_exhaustion_never_calls_oracle():
    observed = []
    oracle = benchmark.Oracle(lambda mask: observed.append(mask) or .5, 2)
    oracle.query(1); oracle.query(1)
    with pytest.raises(RuntimeError, match='exhausted'): oracle.query(1)
    assert observed == [1, 1]
    assert len(oracle.ledger) == 2


@pytest.mark.parametrize('invalid', [np.nan, np.inf, -.1, 1.1, None])
def test_invalid_scores_are_failed_attempts_not_ranked_results(invalid):
    row = benchmark.run_one(lambda mask: invalid, 'ppo', 0, 20)
    assert not row['completed'] and row['best_score'] is None
    assert row['queries'] == row['evaluator_attempts'] == 1
    assert row['ledger'][0]['status'] == 'failed'


def test_exception_after_valid_attempt_preserves_ledger_but_not_ranked_result():
    calls = []
    def evaluator(mask):
        calls.append(mask)
        if len(calls) == 2: raise OSError('synthetic failed acquisition')
        return .5
    row = benchmark.run_one(evaluator, 'evolution', 0, 20)
    assert row['queries'] == 2 and not row['completed'] and row['best_score'] is None
    assert [r['status'] for r in row['ledger']] == ['valid', 'failed']


@pytest.mark.parametrize('advantage', [-.7, .7])
def test_ppo_gradient_matches_finite_differences_and_advantage_direction(advantage):
    state, allowed, action = np.array([.5, 1.]), np.array([0, 3, 5]), 3
    actor = np.zeros((2, 12))
    old = 1/3
    objective, gradient = benchmark.policy_gradient(actor, state, allowed, action, old, advantage)
    assert objective == pytest.approx(advantage)
    for i in range(2):
        for j in allowed:
            plus, minus = actor.copy(), actor.copy()
            plus[i, j] += 1e-6; minus[i, j] -= 1e-6
            numeric = (benchmark.policy_gradient(plus, state, allowed, action, old, advantage)[0]
                - benchmark.policy_gradient(minus, state, allowed, action, old, advantage)[0]) / 2e-6
            assert gradient[i, j] == pytest.approx(numeric, abs=1e-9)
    improved = benchmark.probabilities(actor + .01*gradient, state, allowed)[1]
    assert (improved > old) == (advantage > 0)
    assert np.all(gradient[:, [1, 2, 4, 6, 7, 8, 9, 10, 11]] == 0)


@pytest.mark.parametrize('logit,advantage', [(2., 1.), (-2., -1.)])
def test_ppo_clipped_plateau_has_zero_gradient(logit, advantage):
    actor = np.array([[logit, 0.]])
    objective, gradient = benchmark.policy_gradient(actor, np.ones(1), np.array([0, 1]),
                                                   0, .5, advantage)
    assert objective == pytest.approx((1.2 if advantage > 0 else .8)*advantage)
    assert np.all(gradient == 0)


def test_full_ppo_update_increases_probability_of_advantaged_action():
    actor, critic = np.zeros((15, 12)), np.zeros(15)
    state, allowed = benchmark.features(0, 4, 0), np.array([0, 1])
    batch = [dict(state=state, allowed=allowed, action=action,
        old_probability=.5, **{'return': value}) for action, value in [(0, 1.), (1, 0.)]]
    benchmark.update(actor, critic, batch)
    assert benchmark.probabilities(actor, state, allowed)[0] > .5
    assert np.isfinite(critic).all() and np.linalg.norm(critic) > 0


@pytest.mark.parametrize('source', ['physical', 'released_labels'])
def test_unqualified_physics_is_rejected_before_any_oracle_call(source):
    def forbidden(mask): raise AssertionError('Must not call')
    with pytest.raises(ValueError, match='qualification'):
        benchmark.run_benchmark(forbidden, source=source)


def test_missing_or_duplicate_seed_and_invalid_domain_fail_before_evaluation():
    for seeds in ((), (0, 0), (-1,), (True,)):
        with pytest.raises(ValueError): benchmark.run_benchmark(seeds=seeds)
    oracle = benchmark.Oracle(lambda mask: pytest.fail('Must not evaluate'), 1)
    with pytest.raises(ValueError): oracle.query(4095)
    assert oracle.ledger == []


def test_unknown_callback_cannot_claim_zero_underlying_physics_solves():
    report = benchmark.run_benchmark(lambda mask: .5, budget=4, seeds=(0,))
    assert report['tdgl_solves'] is None
    assert report['oracle_provenance'] == 'caller_supplied_unverified'
    assert report['budget_unit'] == 'oracle_query_not_physical_solve'
    known = benchmark.run_benchmark(budget=4, seeds=(0,))
    assert known['tdgl_solves'] == 0 and known['oracle_provenance'] == 'built_in_known_truth'


def test_constant_oracle_zero_advantages_and_ties_remain_finite():
    report = benchmark.run_benchmark(lambda mask: 0., budget=32, seeds=(0, 1))
    assert report['completed']
    assert all(row['queries'] == 32 and row['best_score'] == 0 for row in report['rows'])


@pytest.mark.parametrize('advantage', [-.8, .8])
def test_ppo_gradient_at_nonzero_policy_parameters(advantage):
    actor = np.random.default_rng(85).normal(0, .1, (3, 12))
    state, allowed, action = np.array([.2, -.7, 1.]), np.array([1, 4, 7]), 4
    old = float(benchmark.probabilities(actor, state, allowed)[1]) * .95
    _, gradient = benchmark.policy_gradient(actor, state, allowed, action, old, advantage)
    for i in range(3):
        for j in allowed:
            plus, minus = actor.copy(), actor.copy()
            plus[i, j] += 1e-6; minus[i, j] -= 1e-6
            numeric = (benchmark.policy_gradient(plus, state, allowed, action, old, advantage)[0]
                - benchmark.policy_gradient(minus, state, allowed, action, old, advantage)[0]) / 2e-6
            assert gradient[i, j] == pytest.approx(numeric, abs=1e-9)
