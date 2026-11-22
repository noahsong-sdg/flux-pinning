"""Copy the existing dependency store; do not install or change packages."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'installation-audit-v1/install-001/depot'
TARGET = Path('/Users/noahs/omega/nb-portable-check-v1-depot')


def inventory(root, deadline):
    digest = hashlib.sha256()
    size = count = 0
    for path in sorted(root.rglob('*')):
        if time.monotonic() > deadline:
            raise TimeoutError('Dependency copy verification deadline')
        relative = str(path.relative_to(root))
        if path.is_symlink():
            target = path.readlink()
            if target.is_absolute() and str(target).startswith(str(ROOT.parents[3])):
                raise ValueError('Absolute research-tree symlink: ' + relative)
            row = [relative, 'symlink', str(target)]
        elif path.is_file():
            size += path.stat().st_size
            if size > 1024**3:
                raise ValueError('Dependency store exceeds 1 GiB logical budget')
            hashed = hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(1024**2), b''):
                    hashed.update(block)
            row = [relative, 'file', path.stat().st_size, hashed.hexdigest()]
            count += 1
        else:
            continue
        digest.update((json.dumps(row, separators=(',', ':')) + '\n').encode())
    return dict(tree_sha256=digest.hexdigest(), logical_bytes=size, files=count)


def main():
    started = time.monotonic()
    receipt = dict(accepted=False, source=str(SOURCE), target=str(TARGET),
                   scope='Same-host copy-on-write dependency reuse; not a clean installation.')
    try:
        if TARGET.exists() or TARGET.is_symlink():
            raise FileExistsError(TARGET)
        if shutil.disk_usage(TARGET.parent).free < 3 * 1024**3:
            raise RuntimeError('Dependency preparation disk reserve')
        before = inventory(SOURCE, started + 120)
        subprocess.run(['/bin/cp', '-cR', str(SOURCE), str(TARGET)], timeout=60, check=True)
        copied = inventory(TARGET, started + 120)
        after = inventory(SOURCE, started + 120)
        if before != copied or before != after:
            raise ValueError('Dependency contents changed or failed to copy')
        receipt.update(accepted=True, inventory=copied)
    except BaseException as error:
        receipt['failure'] = repr(error)
        raise
    finally:
        receipt['wall_seconds'] = time.monotonic() - started
        (ROOT / 'DEPENDENCY_COPY.json').write_text(json.dumps(receipt, indent=2) + '\n')


if __name__ == '__main__':
    main()
