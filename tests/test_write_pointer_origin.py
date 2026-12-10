"""Small known-truth fixtures; no solver, simulation or archive modification."""
from pathlib import Path
import json
import sys

import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import write_pointer_origin as candidate
from metadata_checksum_reference import checksum


def test_exact_zero_run_and_censored_window(tmp_path):
    path = tmp_path/'zero.bin'
    path.write_bytes(b'a'*31+bytes(1537)+b'b'*31)
    row = candidate.context(candidate.Reads(path), dict(address=100, size=512, kind='test'))
    assert row['zero_run']['start'] == 31 and row['zero_run']['end'] == 1568
    assert not row['zero_run']['left_censored'] and not row['zero_run']['right_censored']
    path.write_bytes(bytes(4*candidate.WINDOW))
    row = candidate.context(candidate.Reads(path), dict(address=candidate.WINDOW+10,size=512,kind='test'))
    assert row['zero_run']['left_censored'] and row['zero_run']['right_censored']
    assert row['zero_run']['start_mod4096'] is None
    assert row['zero_run']['end_mod4096'] is None


def block():
    data = bytearray(16384)
    data[:17] = b'FHDB\x00'+(777).to_bytes(8,'little')+(65536).to_bytes(4,'little')
    record = b'\x01\x04'+(1).to_bytes(8,'little')+b'\x042867'+(123).to_bytes(8,'little')
    data[21:44] = record
    data[17:21] = checksum(bytes(data)).to_bytes(4,'little')
    return bytes(data)


def target():
    return dict(heap=dict(address=777), current=dict(address=0,size=16384,logical=65536),
                records=[dict(index=2867,heap_offset=65557,object_length=23)])


def test_cross_chunk_alternate_and_invalid_checksum(tmp_path,monkeypatch):
    path = tmp_path/'alternates.bin'
    monkeypatch.setattr(candidate,'CHUNK',32768)
    data = bytearray(2*candidate.CHUNK)
    first, crossing = 200, candidate.CHUNK-8
    data[first:first+16384] = block()
    data[first+100] ^= 1
    data[crossing:crossing+16384] = block()
    path.write_bytes(data)
    before = candidate.old.old.prior.original.digest(path)
    result = candidate.search(candidate.Reads(path), target())
    assert result['complete'] and result['scanned_bytes'] == len(data)
    assert [r['address'] for r in result['candidates']] == [first,crossing]
    assert result['candidates'][0]['status'] == 'checksum_mismatch'
    assert result['candidates'][1]['all_sample_records_match']
    assert candidate.old.old.prior.original.digest(path) == before
    mismatched = target()
    mismatched['records'][0]['index'] = 2868
    assert not candidate.alternate(candidate.Reads(path),crossing,mismatched)['all_sample_records_match']


def test_candidate_and_read_caps(tmp_path):
    path = tmp_path/'many.bin'
    path.write_bytes(block()*17)
    with pytest.raises(ValueError,match='candidate cap'):
        candidate.search(candidate.Reads(path),target())
    reader = candidate.Reads(path)
    with pytest.raises(ValueError,match='bounded'):
        reader.read(reader.size,1)
    reader.total = 6*1024**2
    with pytest.raises(ValueError,match='cap'):
        reader.read(0,1)


def test_current_allocation_query(tmp_path):
    path = tmp_path/'extent.bin'
    path.write_bytes(block())
    before = candidate.old.old.prior.original.digest(path)
    row = candidate.allocation(path,0)
    assert set(row) == {'stat_blocks_512','SEEK_DATA','SEEK_HOLE'}
    assert candidate.old.old.prior.original.digest(path) == before


def test_stale_input_is_rejected(tmp_path,monkeypatch):
    path, seal = tmp_path/'old-input.bin',tmp_path/'seal.json'
    path.write_bytes(b'original')
    digest = candidate.old.old.prior.original.digest
    seal.write_text(json.dumps({'files':{str(path):digest(path)}}))
    expected = digest(seal)
    monkeypatch.setattr(candidate.old,'frozen',lambda _:163)
    monkeypatch.setattr(candidate,'SEAL',seal)
    assert candidate.frozen(expected) == 1
    path.write_bytes(b'changed')
    with pytest.raises(ValueError,match='Frozen origin evidence'):
        candidate.frozen(expected)
