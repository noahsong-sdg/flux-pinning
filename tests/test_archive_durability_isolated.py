import importlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def control(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path('benchmarks/paper-reproduction').resolve()))
    module = importlib.import_module('archive_durability_isolated')
    monkeypatch.chdir(tmp_path)
    Path('archive-durability-isolated-freeze.json').write_text('{"files": {}}')
    monkeypatch.setattr(module.resource, 'setrlimit', lambda *args: None)
    return module


def test_shared_budget_rejects_before_creation(control, monkeypatch):
    monkeypatch.setattr(control, 'FILE_CAP', 16)
    old = Path('archive-durability-v1')
    old.mkdir()
    (old/'default.h5').write_bytes(b'x'*17)
    with pytest.raises(RuntimeError, match='128MiB budget'):
        control.main('write')
    assert not control.ROOT.exists()


def test_stale_hash_rejected_before_content_check(control, monkeypatch):
    control.ROOT.mkdir()
    (control.ROOT/'default.h5').write_bytes(b'changed')
    (control.ROOT/'write.json').write_text(json.dumps(dict(passed=True,
        arms={'default': {'sha256': 'stale'}})))
    monkeypatch.setattr(control, 'check', lambda *args: pytest.fail('Must reject hash first'))
    with pytest.raises(AssertionError):
        control.main('read')
    assert not (control.ROOT/'read.json').exists()


def test_wrapper_requests_default_only(control, monkeypatch):
    calls = []
    def fake_make(path, count, sync):
        calls.append((path.name, count, sync))
        return {'passed': True}
    monkeypatch.setattr(control, 'make', fake_make)
    control.main('write')
    assert calls == [('default.h5', 3930, False)]
