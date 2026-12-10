import pytest
from flux_pinning.reproduction import bisect_onset, classify


def test_bracket_contains_known_crossing():
    calls = []
    def evaluate(j):
        calls.append(j)
        return 'below' if j < .43 else 'above'
    result = bisect_onset(evaluate, 0, .8, .025, 8)
    assert result['status'] == 'bracketed'
    assert result['lower'] < .43 <= result['upper']
    assert result['upper'] - result['lower'] == pytest.approx(.025)
    assert result['points'] == len(calls)


def test_unresolved_midpoint_preserves_certified_bracket():
    result = bisect_onset(lambda j: 'below' if j == 0 else
                          'above' if j == .8 else 'unresolved', 0, .8, .025, 8)
    assert result == dict(status='time_unresolved', lower=0, upper=.8, points=3)


def test_no_score_for_missing_upper_crossing():
    assert bisect_onset(lambda j: 'below', 0, .8, .025, 8)['status'] == 'unbracketed'


def test_attempt_budget_not_exceeded():
    result = bisect_onset(lambda j: 'below' if j < .43 else 'above', 0, .8, .025, 2)
    assert result['status'] == 'budget_exhausted'
    assert result['points'] == 2


def test_failed_evaluation_propagates():
    def fail(j):
        raise RuntimeError('solver failed')
    with pytest.raises(RuntimeError, match='solver failed'):
        bisect_onset(fail, 0, .8, .025, 8)


def test_four_block_classification_and_voltage_conventions():
    assert classify([.03] * 4, .02) == 'above'
    assert classify([.03] * 4, .08) == 'below'
    assert classify([.01, .03, .03, .03], .02) == 'unresolved'
    assert classify([-.03] * 4, .02) == 'above'
    with pytest.raises(ValueError):
        classify([float('nan')] * 4, .02)


def test_sign_reversing_blocks_do_not_certify_dc_voltage():
    assert classify([.03, -.03, .03, -.03], .02) == 'unresolved'


def test_exact_grid_width_does_not_buy_spurious_extra_midpoint():
    calls = []
    def evaluate(j):
        calls.append(j)
        return 'below' if j < .39 else 'above'
    result = bisect_onset(evaluate, .35, .4, .025, 8)
    assert result['status'] == 'bracketed'
    assert result['lower'] == .375
    assert result['upper'] == .4
    assert calls == [.35, .4, .375]
