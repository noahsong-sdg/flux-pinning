from dataclasses import asdict

import pytest

from flux_pinning.physics import Config
from flux_pinning.qualification import certified_bracket, check_cache
from flux_pinning.sweep import PROTOCOL


def row(j, blocks, mean=None):
    return dict(J_over_Jdp=j, block_means_V0=blocks,
                mean_V0=sum(blocks)/4 if mean is None else mean)


def test_exact_grid_and_signed_crossing():
    result = certified_bracket([row(.375, [0]*4), row(.4, [-.03]*4)], .02)
    assert result['status'] == 'certified'
    assert result['width'] == pytest.approx(.025)


def test_unresolved_point_is_not_bridged():
    result = certified_bracket([row(.375, [0]*4), row(.3875, [0, .03, 0, .03]),
                                row(.4, [.03]*4)], .02)
    assert result['status'] == 'unresolved'


def test_reversal_and_inconsistent_mean_rejected():
    assert certified_bracket([row(.375, [.03]*4), row(.4, [0]*4)], .02)['status'] == 'nonmonotone'
    assert certified_bracket([row(.4, [.03]*4, mean=0)], .02)['status'] == 'inconsistent_dc_mean'


def test_cache_requires_current_protocol_and_physics():
    config = Config()
    check_cache(config, asdict(config), dict(protocol=PROTOCOL))
    with pytest.raises(ValueError, match='Stale'):
        check_cache(config, asdict(config), dict(protocol='old'))
    changed = {**asdict(config), 'solve_time': config.solve_time + 1}
    with pytest.raises(ValueError, match='settings differ'):
        check_cache(config, changed, dict(protocol=PROTOCOL))
