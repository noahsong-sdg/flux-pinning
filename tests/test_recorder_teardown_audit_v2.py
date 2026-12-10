import copy
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import audit_recorder_teardown_v2 as audit


def saved_events():
    # Regression uses the persisted pre-correction record; no HDF5 parsing/run.
    return json.loads(Path('recorder-teardown-v1/write.json').read_text())


def test_original_failure_and_corrected_constructor_close():
    record = saved_events()
    rows = copy.deepcopy(record['events'])
    with pytest.raises(AssertionError):
        audit.old.lifecycle(rows,record['file']['sha256'])
    result = audit.lifecycle(rows,record['file']['sha256'])
    assert result['constructor_read_close_sequences']==[2,3]
    assert result['all_original_rows_validated']
    assert rows==record['events']


@pytest.mark.parametrize('damage',['hash','late_constructor_close','bad_context','missing_main_close'])
def test_retained_core_and_constructor_boundaries(damage):
    record = saved_events()
    rows = copy.deepcopy(record['events'])
    if damage=='hash':
        rows[-1]['sha256'] = '0'*64
    elif damage=='late_constructor_close':
        pair = rows[2:4]
        del rows[2:4]
        rows[10:10] = pair
        for i,row in enumerate(rows):
            row.update(sequence=i,monotonic_ns=i+1)
    elif damage=='bad_context':
        rows[3]['context'] = ['solution_save','close']
    else:
        rows[:] = [row for row in rows if row['sequence'] not in (9,10)]
        for i,row in enumerate(rows):
            row['sequence'] = i
    with pytest.raises(AssertionError):
        audit.lifecycle(rows,record['file']['sha256'])
