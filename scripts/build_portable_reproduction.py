"""Build a deterministic, self-contained ZIP; run with standard-library Python."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


def build(source, out):
    if out.resolve().is_relative_to(source.resolve()):
        raise ValueError('ZIP must be outside its source inventory')
    paths = sorted(source.rglob('*'))
    if any(p.is_symlink() for p in paths):
        raise ValueError('No symlinks in portable bundle')
    entries = [p for p in paths if p.is_file() and p != source/'MANIFEST.json']
    if sum(p.stat().st_size for p in entries) > 64*1024**2:
        raise ValueError('Bundle exceeds 64 MiB')
    manifest = dict(format_version=1, sha256={p.relative_to(source).as_posix():
        hashlib.sha256(p.read_bytes()).hexdigest() for p in entries})
    (source/'MANIFEST.json').write_text(json.dumps(manifest, indent=2)+'\n')
    with zipfile.ZipFile(out, 'x', compression=zipfile.ZIP_STORED) as archive:
        for p in sorted(entries+[source/'MANIFEST.json']):
            info = zipfile.ZipInfo('flux-evaluator-reproduction/'+p.relative_to(source).as_posix(),
                                   date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, p.read_bytes())
    print(json.dumps(dict(zip_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                          zip_bytes=out.stat().st_size, files=len(entries)+1, simulations_run=0)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    build(a.source, a.out)
