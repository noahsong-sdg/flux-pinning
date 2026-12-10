"""Lossless point archives sharing one immutable device; no solver execution."""
import hashlib
import json
from pathlib import Path
import re

import h5py
import numpy as np

from .compact_storage import valid_running_state

SHARED = 'shared-geometry.h5'
INDEX = 'storage-manifest.json'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def exact(left, right):
    a, b = np.asarray(left), np.asarray(right)
    return (a.shape == b.shape and a.dtype == b.dtype
            and (np.array_equal(a, b) if a.dtype.hasobject else a.tobytes() == b.tobytes()))


def compare(left, right, path=''):
    """Compare every logical path, including linked device and valid scalars."""
    if set(left.attrs) != set(right.attrs):
        raise ValueError(f'Attribute names differ: {path}')
    for key in left.attrs:
        if not exact(left.attrs[key], right.attrs[key]):
            raise ValueError(f'Attribute differs: {path}/{key}')
    if isinstance(left, h5py.Dataset):
        if (not isinstance(right, h5py.Dataset) or left.dtype != right.dtype
                or left.shape != right.shape or not exact(left[()], right[()])):
            raise ValueError(f'Dataset differs: {path}')
        return
    if not isinstance(right, h5py.Group) or set(left) != set(right):
        raise ValueError(f'Group differs: {path}')
    if path.endswith('/running_state'):
        arrays = valid_running_state({name: left[name][()] for name in left})
        for name, array in arrays.items():
            a, b = left[name], right[name]
            if a.dtype != b.dtype or not exact(array, b[()]):
                raise ValueError(f'Scalar differs: {path}/{name}')
            if set(a.attrs) != set(b.attrs) or any(not exact(a.attrs[k], b.attrs[k]) for k in a.attrs):
                raise ValueError(f'Scalar attributes differ: {path}/{name}')
        return
    for name in left:
        compare(left[name], right[name], path+'/'+name)


def _copy(source, target, *, link_device=False, path=''):
    for name, value in source.attrs.items():
        target.attrs[name] = value
    arrays = None
    if path.endswith('/running_state'):
        arrays = valid_running_state({name: source[name][()] for name in source})
    for name, obj in source.items():
        location = path+'/'+name
        if link_device and location == '/solution/device':
            target[name] = h5py.ExternalLink(SHARED, '/device')
        elif isinstance(obj, h5py.Group):
            _copy(obj, target.create_group(name, track_order=True),
                  link_device=link_device, path=location)
        else:
            data = obj[()] if arrays is None else arrays[name]
            kwargs = {}
            array = np.asarray(data)
            if array.ndim and array.size and obj.dtype.kind in 'biufc':
                kwargs = dict(compression='gzip', compression_opts=1, shuffle=True)
            dataset = target.create_dataset(name, data=data, dtype=obj.dtype, **kwargs)
            for key, value in obj.attrs.items():
                dataset.attrs[key] = value


def create_shared(device_path, root):
    root = Path(root)
    with h5py.File(device_path, 'r') as device, h5py.File(root/SHARED, 'x') as output:
        _copy(device, output.create_group('device', track_order=True))
        compare(device, output['device'])
    digest = sha(root/SHARED)
    value = dict(format='shared-device-v1', files={SHARED: digest})
    with (root/INDEX).open('x') as stream:
        json.dump(value, stream, indent=2)
    return digest


def verify(root):
    """Reject missing/stale/unregistered points and arbitrary external links."""
    root = Path(root)
    index = json.loads((root/INDEX).read_text())
    if index['format'] != 'shared-device-v1' or SHARED not in index['files']:
        raise ValueError('Invalid shared-device manifest')
    expected_points = set()
    for name, digest in index['files'].items():
        if name != SHARED and not re.fullmatch(r'point-\d{2}\.h5', name):
            raise ValueError('Unrecognized archive member')
        if not (root/name).is_file() or sha(root/name) != digest:
            raise ValueError(f'Missing or changed archive: {name}')
        if name != SHARED:
            expected_points.add(name)
    if {p.name for p in root.glob('point-*.h5')} != expected_points:
        raise ValueError('Unregistered point archive')

    def links(group, path='', ancestors=frozenset()):
        identity = h5py.h5o.get_info(group.id).addr
        if identity in ancestors:
            raise ValueError('Cyclic hard links are not an archive tree')
        ancestors = ancestors | {identity}
        count = 0
        for name in group:
            location = path+'/'+name
            link = group.get(name, getlink=True)
            if isinstance(link, h5py.ExternalLink):
                if (location, link.filename, link.path) != ('/solution/device', SHARED, '/device'):
                    raise ValueError('Unregistered external link')
                if not isinstance(group[name], h5py.Group):
                    raise ValueError('Shared device is missing')
                count += 1
            elif not isinstance(link, h5py.HardLink):
                raise ValueError('Unregistered soft link')
            elif isinstance(group[name], h5py.Group):
                count += links(group[name], location, ancestors)
        return count
    for name in index['files']:
        with h5py.File(root/name, 'r') as file:
            count = links(file)
            if name == SHARED:
                if set(file) != {'device'} or count:
                    raise ValueError('Invalid shared device archive')
            elif count != 1:
                raise ValueError('Point must link exactly one shared device')
    return index


def pack_point(source_path, destination):
    destination = Path(destination)
    root = destination.parent
    index = verify(root)
    if not re.fullmatch(r'point-\d{2}\.h5', destination.name):
        raise ValueError('Point must use a registered point-NN.h5 basename')
    with h5py.File(source_path, 'r') as source:
        with h5py.File(root/SHARED, 'r') as shared:
            compare(source['solution/device'], shared['device'])
        with h5py.File(destination, 'x') as target:
            _copy(source, target, link_device=True)
        with h5py.File(destination, 'r') as target:
            compare(source, target)
    index['files'][destination.name] = sha(destination)
    temporary = root/(INDEX+'.tmp')
    with temporary.open('x') as stream:
        json.dump(index, stream, indent=2)
    temporary.replace(root/INDEX)
    verify(root)
    return index['files'][destination.name]
