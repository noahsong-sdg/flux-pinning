"""Copy the frozen Nb closure unchanged; never install packages or run solvers."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat

HERE = Path(__file__).resolve().parent
LIMIT = 8 * 1024**2
FLOOR = 1024**3


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative(name):
    p = Path(name)
    if p.is_absolute() or '..' in p.parts or str(p) != name or name == '.':
        raise ValueError('Noncanonical bundle path: ' + name)
    return p


def regular(root, name):
    p = root / relative(name)
    for part in [p, *p.parents]:
        if part == root.parent:
            break
        if part.is_symlink():
            raise ValueError('Symlink in closure: ' + str(part))
    if not stat.S_ISREG(p.stat().st_mode):
        raise ValueError('Not a regular file: ' + name)
    return p


def checked(root, manifest):
    if manifest.get('schema') != 'portable-nb-closure-v1':
        raise ValueError('Unsupported closure schema')
    files = manifest['files']
    data = {}
    for name, row in files.items():
        body = regular(root, name).read_bytes()
        if len(body) != row['bytes'] or digest(body) != row['sha256']:
            raise ValueError('Changed closure: ' + name)
        data[name] = body
    required = {'isome-reference/INPUTS.json'}
    for folder in ('current-scalar-v1', 'decision-contract-v1'):
        pinfile = folder + '/SOURCES.json'
        required.add(pinfile)
        for name, sha in json.loads(data[pinfile]).items():
            # Original current-scalar pins intentionally name two sibling helpers.
            path = (root / folder / name).resolve()
            rel = path.relative_to(root.resolve()).as_posix()
            required.add(rel)
            if rel not in data or digest(data[rel]) != sha:
                raise ValueError('Missing or stale dependency: ' + rel)
    if set(files) != required:
        raise ValueError('Closure differs from declared runtime/provenance packs')
    if sum(map(len, data.values())) > LIMIT:
        raise ValueError('Bundle exceeds 8 MiB')
    return data


def verify(root, manifest):
    data = checked(root, manifest)
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if actual != set(data) | {'BUNDLE_MANIFEST.json'}:
        raise ValueError('Unexpected or missing bundle files')
    if json.loads((root / 'BUNDLE_MANIFEST.json').read_text()) != manifest:
        raise ValueError('Bundle manifest differs')
    return {'status': 'bundle-verified', 'files': len(data),
            'payload_bytes': sum(map(len, data.values())), 'solver_run': False}


def build(source, destination, manifest):
    source, destination = Path(source).resolve(), Path(destination).absolute()
    if destination.is_symlink() or destination.exists():
        raise FileExistsError('Destination must be exclusive')
    parent = destination.parent.resolve(strict=True)
    if parent == source or source in parent.parents:
        raise ValueError('Bundle must be outside source checkout layout')
    if parent != destination.parent:
        raise ValueError('Noncanonical destination parent')
    data = checked(source, manifest)
    encoded = (json.dumps(manifest, indent=2, sort_keys=True) + '\n').encode()
    total = sum(map(len, data.values())) + len(encoded)
    if total > LIMIT or shutil.disk_usage(parent).free < FLOOR + total + 64 * 1024**2:
        raise ValueError('Bundle capacity or disk admission refused')
    destination.mkdir()
    # Errors preserve the partial directory; there is no cleanup or retry fallback.
    for name, body in sorted(data.items()):
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write(body)
    with (destination / 'BUNDLE_MANIFEST.json').open('xb') as f:
        f.write(encoded)
    checked(source, manifest)
    return verify(destination, manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('build', 'verify'))
    parser.add_argument('directory', type=Path)
    parser.add_argument('--source', type=Path, default=HERE.parent)
    parser.add_argument('--manifest', type=Path, default=HERE / 'FILES.json')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    result = build(args.source, args.directory, manifest) if args.mode == 'build' else verify(args.directory.resolve(), manifest)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
