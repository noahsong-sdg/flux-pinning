"""Continuation provenance and unchanged-decision tests; no TDGL execution."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('continuation_reader', Path(__file__).parents[1]/'benchmarks/edge-bulk-continuation/audit_continuation.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def metadata(index):
    return dict(zip(('recipe', 'control', 'mesh_edge_um', 'dt_max'), reader.ARMS[index])) | dict(
        index=index, original_arm=index, provenance='new_independent_start',
        science_sha256=reader.PHYSICS, executable_sha256='new-seal')


def test_exact_missing_arm_schedule():
    assert reader.SCHEDULE == [[4], [5, 6], [7, 8]]
    assert reader.COUNTS == (1, 3, 5)
    assert [i for batch in reader.SCHEDULE for i in batch] == list(range(4, 9))


@pytest.mark.parametrize('key,value', [('original_arm', 3), ('index', 5),
    ('provenance', 'resumed_failed_state'), ('science_sha256', 'new-physics'),
    ('executable_sha256', reader.OLD_EXECUTABLE), ('dt_max', .003)])
def test_stale_or_changed_physics_metadata_rejected(key, value):
    row = metadata(4)
    reader.check_new_metadata(row, 4, 'new-seal')
    row[key] = value
    with pytest.raises(AssertionError): reader.check_new_metadata(row, 4, 'new-seal')


def test_partial_combined_set_cannot_be_qualified():
    with pytest.raises(AssertionError): reader.summarize([{}]*8)


def test_original_and_new_rows_use_identical_frozen_science_decision():
    rows = []
    for i, (name, control, edge, cap) in enumerate(reader.ARMS):
        fields = {k: dict(clean=.003, bulk=.002, edge=.001)[name]
                  for k in ('100:400', '500:800', '500:600', '600:700', '700:800')}
        rows.append(dict(metadata=dict(index=i, recipe=name, control=control,
            mesh_edge_um=edge, dt_max=cap), raw=dict(field_proxy=fields, dt_max=cap)))
    result = reader.summarize(rows)
    assert result['numerical_qualification'] == 'passed' and result['direction'] == 'edge_lower'
    rows[7]['raw']['field_proxy']['500:800'] += .01
    result = reader.summarize(rows)
    assert result['numerical_qualification'] == 'failed' and result['direction'] == 'unresolved'
