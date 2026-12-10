import json
from pathlib import Path
import signal
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from utc_deadline import supervise


def test_wall_jump_stops_child_even_when_guest_monotonic_would_not_advance(tmp_path):
    class Child:
        code = None
        received = []
        def poll(self): return self.code
        def send_signal(self, sig):
            self.received.append(sig)
            self.code = 0  # An overdue solver returning zero still cannot pass.
        def wait(self): return self.code
    child = Child()
    times = iter([100.,100.,4000.,4000.,4000.,4000.])
    path=tmp_path/'deadline.json'
    code=supervise(['fixture'],3500,path,clock=lambda:next(times),sleep=lambda _:None,spawn=lambda _:child)
    assert code == 124 and child.received == [signal.SIGALRM]
    result=json.loads(path.read_text())
    assert result['status'] == 'deadline_exceeded' and result['child_exit_code'] == 0
    assert result['utc_elapsed_s'] == 3900


def test_real_child_completion_failure_and_nonresponsive_timeout(tmp_path):
    for name, body, expected in [('complete','pass',0),('failure','raise SystemExit(3)',3)]:
        p=tmp_path/(name+'.json')
        assert supervise([sys.executable,'-c',body],5,p,poll_seconds=.01) == expected
        assert json.loads(p.read_text())['status'] == ('complete' if expected == 0 else 'failed')
    p=tmp_path/'timeout.json'
    body='import signal,time; signal.signal(signal.SIGALRM,signal.SIG_IGN); time.sleep(10)'
    assert supervise([sys.executable,'-c',body],.2,p,poll_seconds=.01,grace_seconds=.05) == 124
    result=json.loads(p.read_text())
    assert result['status'] == 'deadline_exceeded' and result['child_exit_code'] == -signal.SIGKILL


def test_existing_audit_record_is_preserved(tmp_path):
    import pytest
    p=tmp_path/'old.json'
    p.write_text('old record')
    with pytest.raises(FileExistsError):
        supervise(['never-start'],1,p)
    assert p.read_text() == 'old record'
