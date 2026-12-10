import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).parents[1]/'benchmarks/paper-reproduction/audit_fixed_current.py'
SPEC = importlib.util.spec_from_file_location('independent_fixed_reader', PATH)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)


def test_independent_cumulative_integral_partial_intervals():
    # A sample straddles both100 and400; the last straddles800.
    dt, voltage = np.array([99., 2., 300., 100., 300.]), np.array([0., 2., 4., 6., 8.])
    result = reader.window_means(dt, voltage)
    assert result['100:400'] == pytest.approx((2+299*4)/300)
    assert result['500:800'] == pytest.approx((6+299*8)/300)
    assert result['500:600'] == pytest.approx((6+99*8)/100)


@pytest.mark.parametrize('dt,v', [([1., 1.], [0., 0.]),
    ([100., 800.], [0., np.nan]), ([0., 801.], [0., 0.])])
def test_incomplete_or_invalid_arrays_never_score(dt, v):
    with pytest.raises(AssertionError): reader.window_means(dt, v)


def test_independent_all28_screens_and_failure_names():
    rows = [dict(metadata={'layout_index': layout}, raw={'means':
        {f'{a}:{b}': .03 if layout == 2 else .004 for a, b in reader.WINDOWS}})
        for arm, layout, edge, dt in reader.ARMS]
    assert reader.decision(rows)['passed']
    assert len(reader.decision(rows)['checks']) == 28
    rows[0]['raw']['means']['100:400'] = .05
    rows[3]['raw']['means']['700:800'] = -.04
    assert {'0_duration', '3_blocks', '3_range'} <= set(reader.decision(rows)['failed'])


def test_opaque_executable_payload_is_not_accepted_as_literal_currents():
    with pytest.raises(AssertionError): reader.literal_currents(b'cos\nsystem\n.')
