"""Small byte fixtures; never import or integrate the TDGL solver."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import metadata_pointers as candidate
import metadata_checksum_reference as reference


def encoded(signature, hashes, children=()):
    data = signature+b'\x00\x05'
    data += b''.join(h.to_bytes(4, 'little')+b'\x01'*7 for h in hashes)
    data += b''.join(address.to_bytes(8, 'little')+bytes([count]) for address, count in children)
    data += reference.checksum(data).to_bytes(4, 'little')
    return data.ljust(512, b'\x00')


def test_checksum_against_installed_hdf5():
    for size in [*range(65), 105, 109, 508, 512, 65536]:
        data = bytes((i*37+19) % 256 for i in range(size))
        assert candidate.checksum(data) == reference.checksum(data)


def test_used_checksum_and_zero_pointer(tmp_path):
    path = tmp_path/'old-fixture.bin'
    path.write_bytes(encoded(b'BTIN', [100], [(512, 1), (1024, 1)])+
                     encoded(b'BTLF', [50])+bytes(512))
    before = candidate.prior.original.digest(path)
    head = dict(node_size=512, record_size=11, depth=1, root=0, nrec=1, total=3)
    rows = candidate.tree(candidate.Raw(path), head)
    assert rows[0]['used_bytes'] == 39
    assert rows[0]['checksum']['covered_bytes'] == 35
    assert rows[0]['children'][1]['field_offset'] == 26
    assert rows[-1]['status'] == 'zero_target'
    assert rows[-1]['address'] == 1024 and rows[-1]['depth'] == 0
    chosen = next(str(i) for i in range(1000) if candidate.checksum(str(i).encode()) > 100)
    assert candidate.route(rows, 0, chosen)['path'] == [0, 1024]
    rows[0]['hashes'] = [candidate.checksum(b'collision')]
    with pytest.raises(ValueError, match='equals separator'):
        candidate.route(rows, 0, 'collision')
    assert candidate.prior.original.digest(path) == before
    damaged = bytearray(path.read_bytes())
    damaged[17] ^= 1
    path.write_bytes(damaged)
    with pytest.raises(ValueError, match='checksum'):
        candidate.tree(candidate.Raw(path), head)


def test_layout_and_unsupported_persisted_header(tmp_path):
    maxima, width, pointers = candidate.capacities(512, 11, 2)
    assert maxima == [r['maximum_records'] for r in reference.layout(512, 11, 8, 2)['levels']]
    assert width == 1 and pointers == [0, 9, 11]
    path = tmp_path/'stale-header.bin'
    path.write_bytes(b'OHDR\x01\x0c\x00'+bytes(64))
    with pytest.raises(ValueError, match='Unsupported object'):
        candidate.link_header(candidate.Raw(path), 0)
    with pytest.raises(ValueError, match='outside'):
        candidate.Raw(path).read(66, 8)


def test_object_header_link_pointer(tmp_path):
    body = b'\x00\x03'+(12).to_bytes(8, 'little')
    body += b''.join(n.to_bytes(8, 'little') for n in (100, 200, 300))
    message = b'\x02'+len(body).to_bytes(2, 'little')+bytes(3)+body
    data = b'OHDR\x02\x0c'+bytes([len(message)])+message
    data += reference.checksum(data).to_bytes(4, 'little')
    path = tmp_path/'header.bin'
    path.write_bytes(data)
    row = candidate.link_header(candidate.Raw(path), 0)
    assert (row['heap'], row['btree'], row['creation_btree']) == (100, 200, 300)
