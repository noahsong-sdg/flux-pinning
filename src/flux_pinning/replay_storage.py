"""Explicit storage-only budget for the released-layout retry."""
from pathlib import Path

from .shared_storage import create_shared, pack_point, verify

MIB = 1024**2
TOTAL_BYTES = 320*MIB
FILE_BYTES = 64*MIB
METADATA_BYTES = 8*MIB
RESERVE_BYTES = 2*FILE_BYTES+METADATA_BYTES
ADMISSION_BYTES = TOTAL_BYTES-RESERVE_BYTES


def usage(root):
    return sum(path.stat().st_size for path in Path(root).rglob('*') if path.is_file())


def check(root):
    files = [p for p in Path(root).rglob('*') if p.is_file()]
    if any(p.stat().st_size > FILE_BYTES for p in files) or usage(root) > TOTAL_BYTES:
        raise RuntimeError('Replay storage cap exceeded; preserve failed files')


def admit(root):
    check(root)
    if usage(root) > ADMISSION_BYTES:
        raise RuntimeError('Replay storage reservation exhausted')


def initialize(root, device):
    """Share a freshly written device, removing only its verified new duplicate."""
    source = Path(root)/'active-device.h5'
    device.to_hdf5(str(source))
    check(root)
    create_shared(source, root)  # compares every logical value before returning
    check(root)
    source.unlink()


def publish(root, index):
    """Pack a closed NEW transient; never delete historical or failed inputs."""
    root = Path(root)
    source = root/f'active-{index:02d}.h5'
    if source.with_suffix('.h5.tmp').exists():
        raise RuntimeError('Recorder temporary file still present; refusing third slot')
    check(root)
    target = root/f'point-{index:02d}.h5'
    pack_point(source, target)  # closes output, compares all values, then hashes
    check(root)
    source.unlink()  # only after exact comparison and manifest verification
    verify(root)
    return target
