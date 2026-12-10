"""No archive access: independent layout arithmetic and installed checksum API."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
from metadata_checksum_reference import checksum, layout


def test_observed_tree_widths():
    result = layout(512, 11, 8, 2)
    assert result['child_record_count_width'] == 1
    assert [r['maximum_records'] for r in result['levels']] == [45, 24, 22]
    assert [r['pointer_width'] for r in result['levels']] == [0, 9, 11]
    assert [r['cumulative_records'] for r in result['levels']] == [45, 1149, 26449]


def test_reference_is_deterministic_and_sensitive():
    data = bytes(range(255))
    assert checksum(data) == checksum(data)
    assert checksum(data) != checksum(data+b'\x00')
    assert checksum(data) != checksum(bytes([data[0]^1])+data[1:])


def test_unsupported_layout_stops():
    with pytest.raises(ValueError):
        layout(512, 11, 8, 3)
