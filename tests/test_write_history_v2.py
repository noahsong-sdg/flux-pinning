import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
import write_history_v2 as candidate


def test_truncated_progress_glyph_preserves_bytes_and_completion():
    record = dict(status='complete',case='fine_time',files={})
    data = b'\x88\xe2\x96\x88\r'+json.dumps(record).encode()
    text, diagnostic = candidate.decode_log(data)
    assert text.encode('utf-8',errors='surrogateescape') == data
    assert diagnostic == dict(strict_utf8=False,invalid_byte_count=1,
                              first_invalid_byte_offsets=[0],byte_roundtrip=True)
    assert candidate.old.completion(text) == record
    assert json.loads(json.dumps(dict(text=text)))['text'] == text


def test_valid_utf8_and_byte_offsets():
    text, diagnostic = candidate.decode_log('█'.encode()+b'\xff\xfe')
    assert diagnostic['first_invalid_byte_offsets'] == [3,4]
    assert diagnostic['invalid_byte_count'] == 2
    assert candidate.decode_log('█'.encode())[1]['strict_utf8']
