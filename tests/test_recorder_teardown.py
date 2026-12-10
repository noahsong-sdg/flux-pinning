from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import recorder_teardown as replay


def lifecycle():
    events = replay.Events()
    close = events.wrap('close',lambda: None)
    events.wrap('flush',lambda: None)()
    events.wrap('solution_save',close)()
    events.wrap('handler_exit',close)()
    events.wrap('sha',lambda: 'a'*64)()
    events.wrap('integrity',close)()
    events.wrap('sha',lambda: 'a'*64)()
    return events.rows


def test_known_lifecycle_and_reader_close():
    assert replay.ordered(lifecycle()) == dict(order_verified=True,sha256='a'*64)


@pytest.mark.parametrize('damage',['premature_hash','changed_hash','missing_close','clock','error'])
def test_invalid_boundaries_refused(damage):
    rows = lifecycle()
    if damage=='premature_hash':
        first = next(r for r in rows if r['name']=='sha' and r['edge']=='end')
        close = next(r for r in rows if r['name']=='close' and r['context']==['handler_exit','close'])
        first['name'],close['name'] = close['name'],first['name']
    elif damage=='changed_hash':
        rows[-1]['sha256'] = 'b'*64
    elif damage=='missing_close':
        rows[:] = [r for r in rows if r['context']!=['handler_exit','close']]
        for i,r in enumerate(rows):
            r['sequence'] = i
    elif damage=='clock':
        rows[-1]['monotonic_ns'] = 0
    else:
        rows[-1]['edge'] = 'error'
    with pytest.raises(ValueError):
        replay.ordered(rows)


def test_wrapper_forwards_once_and_preserves_exception():
    events, calls = replay.Events(),[]
    marker = object()
    def success(*args,**kwargs):
        calls.append((args,kwargs))
        return marker
    assert events.wrap('success',success)(1,x=2) is marker
    assert calls == [((1,),{'x':2})]
    error = OSError('known failure')
    def fail():
        calls.append('fail')
        raise error
    with pytest.raises(OSError) as caught:
        events.wrap('failure',fail)()
    assert caught.value is error and calls.count('fail')==1
    assert events.rows[-1]['edge']=='error' and not events.stack


def test_unselected_file_call_not_instrumented():
    events = replay.Events()
    assert events.wrap('close',lambda x:x+1,lambda x:False)(4)==5
    assert not events.rows
