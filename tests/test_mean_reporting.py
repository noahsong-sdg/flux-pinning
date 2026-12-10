import json
from pathlib import Path
import runpy


def test_failed_and_incomplete_batches_retain_attempt_cost(tmp_path):
    source = Path(__file__).parents[1]/'benchmarks/paper-reproduction/analyze_mean.py'
    record = runpy.run_path(str(source))['batch_record']
    (tmp_path/'ledger.json').write_text(json.dumps(dict(fresh_attempts=2, completed_points=1)))
    partial = record(tmp_path)
    assert partial['fresh_attempts'] == 2
    assert partial['runtime_s'] is None
    (tmp_path/'failure.json').write_text(json.dumps(dict(
        fresh_attempts=2, completed_points=1, runtime_s=3500, error='timeout')))
    failed = record(tmp_path)
    assert failed['status'] == 'failed'
    assert failed['fresh_attempts'] == 2
    assert failed['runtime_s'] == 3500
