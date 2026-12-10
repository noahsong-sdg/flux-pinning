import sys
from pathlib import Path

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import metadata_forensics as forensic


def test_readonly_stream_and_real_hdf_trace(tmp_path):
    path = tmp_path/'tiny.h5'
    with h5py.File(path, 'x') as file:
        for i in range(3):
            file.create_group(f'data/{i}').attrs['known'] = i
    before = forensic.sha(path)
    for mode in ('link', 'open'):
        row = forensic.probe(path, 1, mode)
        assert row['success'], row.get('error')
        assert row['events'] and row['bytes_read'] > 0
    stream = forensic.ReadTrace(path)
    try:
        assert stream.read(8) == b'\x89HDF\r\n\x1a\n'
        for method in (stream.write, stream.truncate):
            with pytest.raises(PermissionError):
                method(b'no')
    finally:
        stream.close()
    assert forensic.sha(path) == before


def test_trace_limit_is_incomplete_not_valid_negative(tmp_path):
    path = tmp_path/'raw'
    path.write_bytes(b'12345')
    stream = forensic.ReadTrace(path, byte_cap=1)
    try:
        with pytest.raises(RuntimeError, match='budget'):
            stream.readinto(bytearray(2))
        assert stream.incomplete
    finally:
        stream.close()


def test_known_zero_and_repeated_pages(tmp_path):
    path = tmp_path/'pages'
    path.write_bytes(bytes(4096)+b'X'*4096+bytes(4096))
    row = forensic.describe(path, 0, 4096)
    assert row['zero_bytes'] == row['longest_zero_run'] == 4096
    result = forensic.page_matches(path, [row])[row['sha256']]
    assert result == dict(count=2, first_offsets=[0, 8192])
    with pytest.raises(ValueError):
        forensic.describe(path, 12000, 4096)


def test_stale_freeze_refuses(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('old').write_text('changed')
    Path('metadata-forensics-freeze.json').write_text('{"files":{"old":"stale"}}')
    with pytest.raises(RuntimeError, match='Frozen evidence changed'):
        forensic.frozen()
