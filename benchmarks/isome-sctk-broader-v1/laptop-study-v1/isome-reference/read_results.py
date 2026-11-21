"""Independent standard-library saved-output audit. Imports no execution code."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def audit_point(path, temperature, reference, package=ROOT):
    runtime = tomllib.loads((path / "runtime.toml").read_text())
    need(runtime["julia"] == "1.10.10" and runtime["julia_threads"] == runtime["blas_threads"] == 1, "Runtime mismatch")
    need(runtime["isome_module_sha256"] == digest(package / "vendor/IsoME.jl-21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/IsoME.jl"), "Loaded module mismatch")
    parsed = tomllib.loads((path / 'parsed.toml').read_text())
    raw = tomllib.loads((path / 'raw.toml').read_text())
    expected = dict(reference)
    need(set(parsed['parameters']) == set(expected), 'Parameter schema')
    for key, val in expected.items():
        obs = parsed['parameters'][key]
        match = obs == val if isinstance(val, (bool, str)) else math.isfinite(obs) and math.isclose(obs, val, rel_tol=1e-11, abs_tol=1e-12)
        need(match, 'Parameter: ' + key)
    before, active = parsed['parser_arguments'], parsed['solver_arguments']
    need(before['N_it'] == 5000 and active == {**before, 'N_it': 100000}, 'Parser mutation')
    for key in ('mu', 'typEl', 'omega_c', 'muc_ME', 'muc_AD', 'minGap', 'conv_thr', 'N_it', 'cDOS_flag', 'include_Weep', 'mu_flag'):
        need(active[key] == parsed['parameters'][key], 'Native mismatch: ' + key)
    need(raw['arguments_after'] == active and raw['parameters_after'] == parsed['parameters'], 'Solver mutation')
    need(raw['kind'] == 'physics' and raw['arm'] == 'cutoff_converted' and raw['temperature_K'] == temperature, 'Identity')
    need(math.isfinite(raw['z']), 'Nonfinite Z')
    log = (path / 'trace.log').read_text()
    need('warning' not in log.lower(), 'Native warning')
    terminations = [log.count(text) for text in ('Convergence achieved for T =', 'gap value already smaller than', 'Convergence not achieved within')]
    need(sum(terminations) == 1 and terminations[2] == 0, 'Termination failure')
    if terminations[1]:
        need(math.isnan(raw['gap_meV']), 'Threshold sentinel')
        classification = 'hot'
    else:
        gap = raw['gap_meV']
        need(math.isfinite(gap) and gap >= 0, 'Invalid gap')
        classification = 'cold' if gap >= .01 else 'hot'
    rows = [line.split('|') for line in log.splitlines() if re.match(r'^\s*\|\s*\d+\s*\|', line)]
    need(bool(rows), 'Missing iterations')
    n = int(rows[-1][1])
    need(1 <= n <= 100000, 'Iteration limit')
    return classification, n


def inspect(output, package=ROOT):
    result = json.loads((output / 'RESULT.json').read_text())
    manifest = json.loads((package / 'INPUTS.json').read_text())
    need(result['status'] == 'specified_scalar_Nb_bracket_reproduced', 'Unaccepted run')
    need(result['input_manifest_sha256'] == digest(package / 'INPUTS.json'), 'Manifest identity')
    need(result['runner_sha256'] == digest(package / 'run_reference.py'), 'Runner identity')
    need(digest(package / 'EXPECTED_PARAMETERS.json') == manifest['expected_parameters_sha256'], 'Reference identity')
    need(digest(package.parent / 'portable-kernel/run.py') == manifest['supervisor_sha256'], 'Supervisor identity')
    for name, metadata in manifest['files'].items():
        need(digest(package / name) == metadata['sha256'], 'Source/input drift: ' + name)
    reference = json.loads((package / 'EXPECTED_PARAMETERS.json').read_text())
    points = result['points']
    need(len(points) == 9, 'Incomplete bisection')
    low, high = 4., 16.
    evidence = []
    for i, point in enumerate(points):
        t = 4. if i == 0 else 16. if i == 1 else (low + high) / 2
        need(point['temperature_K'] == t, 'Bisection sequence')
        status, n = audit_point(output / f'point-{i:02d}', t, reference, package)
        need(point['status'] == status and point['iterations'] == n, 'Receipt mismatch')
        need(point['receipt']['wall_seconds'] <= 420, 'Point wall budget')
        if i < 2:
            need(status == ('cold' if i == 0 else 'hot'), 'Initial bracket')
        elif status == 'cold':
            low = t
        else:
            high = t
        evidence.append({'temperature_K': t, 'status': status, 'iterations': n})
    need([low, high] == result['bracket_K'] == [15.53125, 15.625], 'Bracket mismatch')
    need(result['wall_seconds'] <= 2405, 'Batch including cleanup tail')
    need(sum(p.stat().st_size for p in output.rglob('*') if p.is_file()) <= 64 * 1024**2, 'Output size')
    return {'accepted': True, 'scope': 'original operational nonlinear threshold bracket only',
            'bracket_K': [low, high], 'points': evidence,
            'result_sha256': digest(output / 'RESULT.json')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.output), indent=2))
