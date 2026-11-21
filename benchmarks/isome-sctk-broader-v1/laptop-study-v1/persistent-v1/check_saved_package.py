"""Restore archived source and run only isolated standard-library saved-data checks."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT=Path(__file__).resolve().parent


def check(output,fixture=False):
    metadata=json.loads((output/'ARCHIVE.json').read_text())
    archive=output/'study.tar.gz'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=metadata['archive_sha256']:
        raise ValueError('Changed archive')
    with tempfile.TemporaryDirectory(prefix='nb-persistent-saved-') as directory:
        root=Path(directory)
        for name in ('read_results.py','session.py','server.jl','fixture.jl',
                     '../matched-reuse-v1/compare.py','../isome-reference/read_results.py'):
            target=root/'persistent-v1'/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,target)
        saved=root/'persistent-v1/saved'
        saved.mkdir()
        for arm in (('fixture',) if fixture else ('isolated','persistent')):
            shutil.copytree(output/arm,saved/arm)
        with tarfile.open(archive) as tar:
            if set(tar.getnames())!=set(metadata['files']):raise ValueError('Archive inventory mismatch')
            for member in tar.getmembers():
                if not member.isfile():raise ValueError('Unexpected non-file archive entry')
                if hashlib.sha256(tar.extractfile(member).read()).hexdigest()!=metadata['files'][member.name]:
                    raise ValueError('Archived source drift')
            tar.extractall(saved,filter='data')
        command=[sys.executable,'-I',str(root/'persistent-v1/read_results.py')]
        if fixture:command.append('--fixture')
        command.append(str(saved))
        completed=subprocess.run(command,cwd=root,capture_output=True,text=True,check=True,timeout=30)
        audit=json.loads(completed.stdout)
        if not audit['accepted']:raise ValueError('Relocated reader failed')
        return {'accepted':True,'scope':'isolated relocated saved-data audit; no Julia or VM',
                'archived_files_checked':len(metadata['files']),'audit':audit}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--fixture',action='store_true')
    args=parser.parse_args()
    print(json.dumps(check(args.output,args.fixture),indent=2))
