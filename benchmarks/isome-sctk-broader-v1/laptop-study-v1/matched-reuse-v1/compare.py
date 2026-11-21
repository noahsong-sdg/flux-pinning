"""Saved-data paired comparison; imports no runner or solver."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import struct
import tomllib

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.parent / 'isome-reference'


def load_reader():
    spec = importlib.util.spec_from_file_location('independent_reader', REFERENCE / 'read_results.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same_scalar(a, b):
    return (math.isnan(a) and math.isnan(b)) or struct.pack('!d', a) == struct.pack('!d', b)


def expected_generated(package):
    source = package / 'vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/TcSearch.jl'
    body = ''.join(source.read_text().splitlines(keepends=True)[23:336])
    edits = [
        ('function solve_eliashberg(', 'function solve_eliashberg_cached('),
        ('    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)',
         '    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)\n    cDOS_flag == 1 && include_Weep == 0 && sparse_sampling_flag == 0 || error("Unqualified cached model")\n    phonon_cache = ScalarPhononCache(Float64(itemp), wsi, lambdai)'),
        ('new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, deltaip, muc_ME, wgCoulomb)',
         'new_data = cached_scalar(phonon_cache, deltaip, muc_ME, wgCoulomb)')]
    for old, new in edits:
        if body.count(old) != 1:
            raise ValueError('Changed nonlinear source anchor')
        body = body.replace(old, new, 1)
    return body.encode()


def audit_variant(output, index, path, point, reader):
    package = output / 'study' / path
    runtime = tomllib.loads((point / 'runtime.toml').read_text())
    result = json.loads((output / path / 'RESULT.json').read_text())
    command = result['points'][index]['receipt']['command']
    if len(command) != 8:
        raise ValueError('Unrecognized point command')
    recorded_package = Path(command[4]).parent
    recorded_output = recorded_package.parent.parent
    expected_module = recorded_package / 'vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl'
    if (recorded_package.name != path or recorded_package.parent.name != 'study'
        or command[3] != '--project=' + str(recorded_package / 'env')
        or float(command[5]) != result['points'][index]['temperature_K']
        or Path(command[6]) != recorded_output / path / f'point-{index:02d}'
        or Path(command[7]) != recorded_package / 'inputs/nb-a2f-mev.dat'
        or Path(runtime['isome_path']) != expected_module):
        raise ValueError('Command/runtime package binding mismatch')
    for filename, groups in [('parsed.toml', ('parser_arguments', 'solver_arguments')),
                             ('raw.toml', ('arguments_after',))]:
        data = tomllib.loads((point / filename).read_text())
        for group in groups:
            if data[group].get('a2f_file') != command[7] or data[group].get('outdir') != command[6]:
                raise ValueError('Actual parser/solver input-path binding mismatch')
    if path == 'cached':
        expected = expected_generated(package)
        if ((point / 'generated_solver.jl').read_bytes() != expected
            or runtime.get('algorithm_variant') != 'exact-scalar-reuse-v1'
            or runtime.get('cache_sha256') != reader.digest(package / 'variant/cached_kernel.jl')
            or runtime.get('loader_sha256') != reader.digest(package / 'variant/load_solver.jl')
            or runtime.get('generated_solver_sha256') != hashlib.sha256(expected).hexdigest()):
            raise ValueError('Cached runtime/source binding mismatch')


def compare(output):
    reader = load_reader()
    audits = {path: reader.inspect(output / path, output / 'study' / path) for path in ('original', 'cached')}
    for index in range(9):
        points = [output / path / f'point-{index:02d}' for path in ('original', 'cached')]
        for path, point in zip(('original', 'cached'), points):
            audit_variant(output, index, path, point, reader)
        raw = [tomllib.loads((p / 'raw.toml').read_text()) for p in points]
        for key in ('z', 'gap_meV'):
            if not same_scalar(raw[0][key], raw[1][key]):
                raise ValueError(f'Changed scalar {key} at point {index}')
        for filename in ('parsed.toml', 'raw.toml'):
            data = [tomllib.loads((p / filename).read_text()) for p in points]
            # Paths differ by design. All numerical parser and solver arguments must match.
            def remove_paths(value):
                if isinstance(value, dict):
                    return {k: remove_paths(v) for k, v in value.items() if k not in ('outdir', 'a2f_file')}
                if isinstance(value, float) and math.isnan(value):
                    return 'documented_nan_sentinel'
                return value
            if remove_paths(data[0]) != remove_paths(data[1]):
                raise ValueError(f'Changed parameters in {filename}, point {index}')
        rows = [[line for line in (p / 'trace.log').read_text().splitlines()
                 if re.match(r'^\s*\|\s*\d+\s*\|', line)] for p in points]
        if not rows[0] or rows[0] != rows[1]:
            raise ValueError(f'Changed printed iteration trajectory at point {index}')
    return {'accepted': True, 'scope': 'operational scalar bracket paired observation', 'audits': audits,
            'same_scalar_output_bits': True, 'same_printed_iteration_rows': True,
            'full_nonlinear_vectors_saved': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    print(json.dumps(compare(parser.parse_args().output), indent=2))
