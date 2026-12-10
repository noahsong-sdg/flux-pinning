from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import audit_production_replay as audit


def test_independent_oracle_on_retained_predecessor_without_new_write():
    path = Path('recorder-teardown-v1/fields.h5')
    before = audit.previous.sha(path)
    result = audit.inspect(path,1025)
    assert result == dict(frames=1025,full_frames=7,datasets_checked=6184,
                          serialized_device_datasets_checked=17)
    assert audit.previous.sha(path)==before


def test_predecessor_is_not_a_production_count_pass():
    with pytest.raises(AssertionError):
        audit.inspect(Path('recorder-teardown-v1/fields.h5'))


def test_unsupported_count_refused_before_file_open():
    with pytest.raises(ValueError):
        audit.inspect(Path('must-not-open'),1024)
