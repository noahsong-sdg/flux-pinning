from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import audit_recorder_teardown as audit


def test_distinct_vm_boundary():
    writer = dict(boot_id='00000000-0000-0000-0000-000000000001',hostname='writer',pid=10)
    reader = dict(boot_id='00000000-0000-0000-0000-000000000002',hostname='reader',pid=10)
    audit.different_vm(writer,reader)
    for key in ('boot_id','hostname'):
        with pytest.raises(AssertionError):
            audit.different_vm(writer,dict(reader,**{key:writer[key]}))


def test_independent_lifecycle_and_hash_refusal():
    rows = []
    def pair(name,parent=(),nested=None):
        def event(edge,context):
            value = dict(sequence=len(rows),name=name,edge=edge,context=list(context),
                         monotonic_ns=len(rows)+1,utc='2026-11-07T00:00:00+00:00')
            if name=='sha' and edge=='end':
                value['sha256'] = 'a'*64
            rows.append(value)
        event('begin',parent)
        if nested:
            pair(nested,(*parent,name))
        event('end',(*parent,name))
    pair('flush')
    pair('solution_save',nested='close')
    pair('handler_exit',nested='close')
    pair('sha')
    pair('integrity',nested='close')
    pair('sha')
    assert audit.lifecycle(rows,'a'*64)['observer_order_verified']
    rows[-1]['sha256'] = 'b'*64
    with pytest.raises(AssertionError):
        audit.lifecycle(rows,'a'*64)
