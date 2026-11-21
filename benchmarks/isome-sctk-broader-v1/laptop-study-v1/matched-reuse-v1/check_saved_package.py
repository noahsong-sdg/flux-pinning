"""Check a saved pair after restoring only its archived source and raw outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent


def check(output):
    metadata = json.loads((output/'ARCHIVE.json').read_text())
    archive = output/'study.tar.gz'
    if hashlib.sha256(archive.read_bytes()).hexdigest() != metadata['archive_sha256']:
        raise ValueError('Changed input archive')
    with tempfile.TemporaryDirectory(prefix='nb-saved-package-') as directory:
        root = Path(directory)
        pair = root/'matched-reuse-v1'
        reference = root/'isome-reference'
        pair.mkdir()
        reference.mkdir()
        shutil.copyfile(ROOT/'compare.py',pair/'compare.py')
        shutil.copyfile(ROOT.parent/'isome-reference/read_results.py',reference/'read_results.py')
        saved = pair/'result'
        saved.mkdir()
        for arm in ('original','cached'):
            shutil.copytree(output/arm,saved/arm)
        with tarfile.open(archive,'r:gz') as tar:
            if set(tar.getnames()) != set(metadata['files']):
                raise ValueError('Archive file inventory mismatch')
            for member in tar.getmembers():
                if not member.isfile():
                    raise ValueError('Unexpected non-file archive member')
                if hashlib.sha256(tar.extractfile(member).read()).hexdigest() != metadata['files'][member.name]:
                    raise ValueError('Archived file content mismatch: '+member.name)
            tar.extractall(saved,filter='data')
        completed = subprocess.run([sys.executable,'-I',str(pair/'compare.py'),str(saved)],
                                   cwd=root,capture_output=True,text=True,check=True,timeout=30)
        audit = json.loads(completed.stdout)
        if not audit['accepted']:
            raise ValueError('Relocated saved-data audit failed')
        return {'accepted':True,'scope':'relocated saved-data audit only; no Julia or VM',
                'archived_files_checked':len(metadata['files']), 'audit':audit}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(json.dumps(check(parser.parse_args().output),indent=2))
