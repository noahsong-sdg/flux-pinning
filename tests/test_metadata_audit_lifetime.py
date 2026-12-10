"""Red regression for the independent audit's healthy-group link lookup."""
import json
from pathlib import Path
import sys

import h5py

sys.path.insert(0, str(Path('benchmarks/paper-reproduction').resolve()))
import audit_metadata_forensics as sealed_audit
import audit_metadata_forensics_v2 as corrected_audit


def test_healthy_link_lookup_retains_identifier():
    with h5py.File.in_memory() as file:
        file.create_group('data/0').attrs['known'] = 0
        file.flush()
        assert len(file.id.get_file_image()) < 1024**2
        original = sealed_audit.attempt(file, 0, 'link')
        parent = file['data']
        identifier = parent.id
        proxy = identifier.links
        info = proxy.get_info(b'0')
        retained = dict(success=True, link_type=int(info.type), target_address=int(info.u))
        print(json.dumps(dict(sealed_attempt=original, retained_parent=retained,
                              retained_identifier_valid=bool(identifier.valid))))
        assert retained['success'] and identifier.valid
        assert not original['success']
        assert 'Invalid location identifier' in original['error']
        assert corrected_audit.attempt(file, 0, 'link') == retained
        assert corrected_audit.attempt(file, 0, 'open') == dict(
            success=True, opened=True, attributes={'known': '0'})
        assert not corrected_audit.attempt(file, 1, 'link')['success']
