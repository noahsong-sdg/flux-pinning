"""Tiny independent-checksum byte fixtures and native healthy link seam."""
from pathlib import Path
import sys

import h5py
import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import heap_links as candidate
from metadata_checksum_reference import checksum


def record(name='42', target=2048):
    return b'\x01\x04'+(7).to_bytes(8, 'little')+bytes([len(name)])+name.encode()+target.to_bytes(8, 'little')


def fixture(tmp_path):
    data = bytearray(4096)
    header = bytearray(146)
    header[:5] = b'FRHP\x00'
    def field(offset, value, width):
        header[offset:offset+width] = value.to_bytes(width, 'little')
    field(5, 7, 2); field(9, 2, 1); field(10, 4096, 4)
    field(110, 4, 2); field(112, 512, 8); field(120, 65536, 8)
    field(128, 32, 2); field(132, 256, 8); field(140, 1, 2)
    header[-4:] = checksum(bytes(header[:-4])).to_bytes(4, 'little')
    data[:146] = header
    indirect = b'FHIB\x00'+bytes(12)+(1024).to_bytes(8, 'little')+b'\xff'*24
    indirect += checksum(indirect).to_bytes(4, 'little')
    data[256:256+len(indirect)] = indirect
    payload = record()
    identifier = b'\x00'+(64).to_bytes(4, 'little')+len(payload).to_bytes(2, 'little')
    node = b'BTLF\x00\x05'+checksum(b'42').to_bytes(4, 'little')+identifier
    node += checksum(node).to_bytes(4, 'little')
    data[512:512+len(node)] = node
    block = bytearray(512)
    block[:5] = b'FHDB\x00'
    block[64:64+len(payload)] = payload
    block[17:21] = checksum(bytes(block)).to_bytes(4, 'little')
    data[1024:1536] = block
    path = tmp_path/'fixture.bin'
    path.write_bytes(data)
    return path, dict(address=512, used_bytes=len(node), checksum=candidate.old.checked(node))


def inspect(path, node):
    raw = candidate.old.Raw(path)
    heap = candidate.heap_header(raw, 0)
    table = candidate.indirect(raw, heap)
    assert [e['logical'] for e in table['entries']] == [0, 512, 1024, 1536]
    return candidate.inspect(raw, heap, 42, node, 0, table)


def test_known_heap_id_embedded_checksum_and_link(tmp_path):
    path, node = fixture(tmp_path)
    before = candidate.old.prior.original.digest(path)
    row = inspect(path, node)
    assert row['status'] == 'verified_link'
    assert row['heap_offset'] == 64 and row['record_address'] == 1088
    assert row['indirect_entry']['field_offset'] == 273
    assert row['decoded'] == dict(name='42', target=2048, creation_order=7)
    assert row['checksum']['covered_bytes'] == 512
    assert candidate.old.prior.original.digest(path) == before
    with h5py.File.in_memory() as file:
        parent = file.create_group('data')
        parent.create_group('42')
        native = parent.id.links.get_info(b'42')
        assert candidate.link_record(record(target=int(native.u)), '42')['target'] == int(native.u)


@pytest.mark.parametrize('mode,expected', [('zero','zero_direct_block'), ('payload','direct_checksum_mismatch'), ('backpointer','invalid_direct_prefix')])
def test_invalid_direct_blocks_are_not_links(tmp_path, mode, expected):
    path, node = fixture(tmp_path)
    data = bytearray(path.read_bytes())
    if mode == 'zero':
        data[1024:1536] = bytes(512)
    else:
        data[1024+(64 if mode == 'payload' else 5)] ^= 1
    path.write_bytes(data)
    row = inspect(path, node)
    assert row['status'] == expected and 'decoded' not in row


def test_stale_header_and_malformed_record(tmp_path):
    path, _ = fixture(tmp_path)
    data = bytearray(path.read_bytes())
    data[4] = 1
    data[142:146] = checksum(bytes(data[:142])).to_bytes(4, 'little')
    path.write_bytes(data)
    with pytest.raises(ValueError, match='Unsupported heap'):
        candidate.heap_header(candidate.old.Raw(path), 0)
    with pytest.raises(ValueError, match='name/record'):
        candidate.link_record(record(), '43')


def test_heap_object_cannot_overlap_prefix(tmp_path):
    path, node = fixture(tmp_path)
    data = bytearray(path.read_bytes())
    data[523:527] = (1).to_bytes(4, 'little')
    data[529:533] = checksum(bytes(data[512:529])).to_bytes(4, 'little')
    path.write_bytes(data)
    node['checksum'] = candidate.old.checked(bytes(data[512:533]))
    with pytest.raises(ValueError, match='overlaps heap prefix'):
        inspect(path, node)


def test_doubling_first_two_rows_equal(tmp_path):
    path, _ = fixture(tmp_path)
    data = bytearray(path.read_bytes())
    data[140:142] = (3).to_bytes(2, 'little')
    data[142:146] = checksum(bytes(data[:142])).to_bytes(4, 'little')
    table = b'FHIB\x00'+bytes(12)+b'\xff'*(12*8)
    table += checksum(table).to_bytes(4, 'little')
    data[256:256+len(table)] = table
    path.write_bytes(data)
    raw = candidate.old.Raw(path)
    entries = candidate.indirect(raw, candidate.heap_header(raw, 0))['entries']
    assert [entries[i]['size'] for i in (0, 4, 8)] == [512, 512, 1024]
    assert [entries[i]['logical'] for i in (0, 4, 8)] == [0, 2048, 4096]


def test_native_file_object_probe_healthy_and_unchanged(tmp_path):
    path = tmp_path/'tiny.h5'
    with h5py.File(path, 'w') as file:
        file.create_group('data/42')
    before = candidate.old.prior.original.digest(path)
    row = candidate.probe(path, 42)
    assert row['success'] and row['native']['success']
    assert row['value'] == row['native']['value']
    assert row['bytes_read'] <= 128*1024 and not row['incomplete']
    assert candidate.old.prior.original.digest(path) == before
