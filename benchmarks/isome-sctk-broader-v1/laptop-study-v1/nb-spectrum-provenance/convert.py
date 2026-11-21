"""Reproduce the frozen Nb input. Convert frequency only; never rescale alpha²F."""
import argparse
import hashlib
from pathlib import Path

SOURCE_SHA = '073acfb3f21156e043baadcab0e11c250ffb2a20af94579e0976da287746693a'
TARGET_SHA = 'c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3'
RY_TO_MEV = 13605.662285137  # Literal constant from pinned IsoME source.


def convert(source):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError('Changed released spectrum')
    rows = ['# frequency[meV] alpha2F; no rescaling']
    for line in data.decode().splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        columns = line.split()
        rows.append(f'{float(columns[0]) * RY_TO_MEV:.17g} {float(columns[1]):.17g}')
    output = ('\n'.join(rows) + '\n').encode()
    if len(rows) != 101 or hashlib.sha256(output).hexdigest() != TARGET_SHA:
        raise ValueError('Frozen conversion mismatch')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = convert(Path(__file__).with_name('pwscf.a2F.dat'))
    with args.output.open('xb') as stream:
        stream.write(data)
    print(TARGET_SHA)
