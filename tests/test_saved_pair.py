import importlib.util
from pathlib import Path

import pytest

PATH = Path(__file__).parents[1]/'benchmarks/paper-reproduction/compare_saved_pair.py'
SPEC = importlib.util.spec_from_file_location('saved_pair', PATH)
pair = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pair)


def test_exact_partial_sample_overlap():
    assert pair.overlap_mean([1., 2., 1.], [2., 8., 4.], .5, 3.5) == 6.333333333333333


@pytest.mark.parametrize('dt,v,start,stop', [([1.], [0.], 0, 2),
    ([0., 1.], [0., 0.], 0, 1), ([1.], [float('nan')], 0, 1)])
def test_invalid_or_incomplete_trace_fails(dt, v, start, stop):
    with pytest.raises(ValueError):
        pair.overlap_mean(dt, v, start, stop)


def test_recrossing_not_reported_as_single_bracket():
    points = [dict(current_uA=i, mean=v) for i, v in [(0, 0), (1, .03), (2, .01), (3, .04)]]
    assert pair.sampled_bounds(points, 'mean')['bracket_uA'] is None


def test_sampled_separation_and_missing_endpoint():
    points = [dict(current_uA=i, mean=v) for i, v in [(0, 0), (1, .01), (2, .02)]]
    assert pair.sampled_bounds(points, 'mean')['bracket_uA'] == [1, 2]
    assert pair.sampled_bounds(points[:2], 'mean')['status'] == 'unbounded'
