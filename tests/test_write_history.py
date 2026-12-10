import importlib.util
import json
from pathlib import Path
import sys

import pytest

BASE = Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location('write_history', BASE/'write_history.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_carriage_return_and_exact_completion():
    record = dict(status='complete', case='fine_time', files={'x':1})
    text = 'progress\r97%\r'+json.dumps(record)+'\n'
    assert module.completion(text) == record


@pytest.mark.parametrize('text', ['', '{"status":"complete"',
    '{"status":"complete","case":"fine_time"}'*2,
    '{"status":"complete","case":"other"}'])
def test_absent_malformed_ambiguous_refused(text):
    with pytest.raises(ValueError):
        module.completion(text)


def test_stale_manifest_refused(tmp_path):
    original = tmp_path/'input.txt'
    original.write_text('before')
    seal = tmp_path/'seal.json'
    seal.write_text(json.dumps({'files':{str(original):module.digest(original)}}))
    expected = module.digest(seal)
    assert module.verify(seal, expected) == 1
    original.write_text('after')
    with pytest.raises(ValueError, match='Frozen input changed'):
        module.verify(seal, expected)


def test_marker_counts_bounded():
    result = module.markers('flush '*20+'\rNo space left on device')
    assert result['flush']['count'] == 20
    assert len(result['flush']['examples']) == 3
    assert result['No space left']['count'] == 1
