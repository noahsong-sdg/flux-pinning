"""Independently reconstruct v2 qualification or a paired scalar transition bracket."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import tomllib

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def toml(path):
    return tomllib.loads(Path(path).read_text())


def parameters(data):
    expected = dict(mu=.3, typEl=10000., omega_c=9000., minGap=.01, conv_thr=1e-5,
                    N_it=100000, min_it=15, nItFullCoul=10, sparseSamplingTemp=2.,
                    cDOS_flag=1, include_Weep=0, mu_flag=1, unscaled_spectrum=True,
                    native_mixing=True, spectrum_points=100,
                    input_sha256='c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3')
    for key, value in expected.items():
        need(data[key] == value, 'Physical parameter: '+key)
    for key in ('lambda', 'BCS_gap_meV', 'muc_ME', 'muc_AD', 'phonon_reference_meV'):
        need(math.isfinite(data[key]) and data[key] > 0, 'Parsed quantity: '+key)
    need(data['mixing_schedule'] == [max(.6, 1.-.05*(i-1)) for i in range(1,17)], 'Mixing schedule')
    return data


def runtime(output):
    data = toml(output/'RUNTIME.toml')
    need(data['julia'] == '1.10.10' and data['julia_threads'] == data['blas_threads'] == 1, 'Runtime')
    need(data['module_sha256'] == sha(ROOT/'vendor/IsoME/src/IsoME.jl'), 'Module source')
    need(data['entrypoint_sha256'] == sha(ROOT/'driver.jl'), 'Entrypoint source')
    need(data['module_path'] == str((ROOT/'vendor/IsoME/src/IsoME.jl').resolve()), 'Loaded module path')
    need(data['generated_adapter_present'] is False, 'Generated adapter loaded')
    need((output/'SOLVER_SOURCE.jl').read_bytes() == (ROOT/'vendor/IsoME/src/TcSearch.jl').read_bytes(), 'Integrated solver snapshot')
    receipt=json.loads((output/'PROCESS.json').read_text())
    need(receipt['accepted'] is True and receipt['returncode']==0 and receipt['pid']==data['pid'], 'Process completion')
    command=receipt['command']
    need(command[1:6]==['--startup-file=no','--history-file=no','--compiled-modules=no',
         '--project='+str(ROOT/'env'),str(ROOT/'driver.jl')], 'Startup flags or source path')
    need(len(data['depots'])==1, 'Depot isolation')
    pins=json.loads((ROOT/'SOURCES.json').read_text())
    need(all(sha(ROOT/name)==digest for name,digest in pins.items()), 'Current source pins')


def completion(output, phase, folders):
    receipt=json.loads((output/'RESULT.json').read_text())
    pins=json.loads((ROOT/'SOURCES.json').read_text())
    need(receipt.get('accepted') is True and receipt.get('phase') == phase and receipt.get('sources') == pins, 'Whole-run completion')
    arms=[json.loads((output/folder/'PROCESS.json').read_text()) for folder in folders]
    need(receipt.get('arms') == arms, 'Outer and arm receipts differ')


def qualification(output, *, complete=True):
    if complete: completion(output.parent, 'qualify', ('qualify',))
    runtime(output)
    qualified = toml(output/'QUALIFIED.toml')
    expected = parameters(qualified['parameters'])
    need(qualified['accepted'] is True and qualified['parser_requests'] == 3, 'Parser fixture')
    for i in range(1,4):
        need(toml(output/f'parser-{i}/parsed.toml')['parameters'] == expected, 'Fresh parser state')
        cache_selection(toml(output/f'parser-{i}/parsed.toml')['arguments_before'], 'original')
    measurements = toml(output/'MEASUREMENTS.toml')
    need(measurements['all_bitwise_equal'] is True and measurements['completed_contexts'] == 3, 'Kernel gate')
    rows = measurements['comparisons']
    cases = {(t,s,w,m) for t in (10.,15.53125,16.) for s in range(1,5)
             for w in (0.,.1,.5,1.) for m in (0.,expected['muc_ME'],.4)}
    actual = {(r['temperature_K'],r['shape'],r['weight'],r['mu']) for r in rows}
    need(len(rows) == 144 and actual == cases, 'Missing/duplicate kernel cases')
    need(all(r['max_absolute_error'] == 0 and r['reference_sha256'] == r['candidate_sha256'] for r in rows), 'Kernel mismatch')
    return dict(accepted=True, parameters=expected, full_vector_cases=len(rows))


def point(path, temperature, sequence, expected):
    parsed = toml(path/'parsed.toml')
    need(parameters(parsed['parameters']) == expected, 'Changed parsed context')
    raw = toml(path/'raw.toml')
    need(raw['temperature_K'] == temperature and raw['sequence'] == sequence, 'Point identity')
    trace = (path/'trace.log').read_text()
    need(not any(word in trace.lower() for word in ('warning','self energy became nan','convergence not achieved within')), 'Failed solve')
    counts = [trace.count(word) for word in ('Convergence achieved for T =','gap value already smaller than')]
    need(sum(counts) == 1, 'Ambiguous termination')
    need(math.isfinite(raw['z']), 'Invalid Z')
    if counts[1]:
        need(math.isnan(raw['gap_meV']), 'Invalid hot sentinel')
        cold = False
    else:
        need(math.isfinite(raw['gap_meV']) and raw['gap_meV'] >= 0, 'Invalid gap')
        cold = raw['gap_meV'] >= .01
    need(raw['cold'] == cold, 'Classification')
    for key, value in (('z',raw['z']),('gap',raw['gap_meV'])):
        need(int(raw[key+'_bits']) == struct.unpack('=Q',struct.pack('=d',value))[0], 'Scalar bits')
    rows = re.findall(r'^\s*\|\s*(\d+)\s*\|.*$',trace,re.MULTILINE)
    full_rows = re.findall(r'^\s*\|\s*\d+\s*\|.*$',trace,re.MULTILINE)
    need(rows and 15 < int(rows[-1]) <= 100000, 'Iteration count')
    # NaN sentinels need equality by encoding, not Python floating comparison.
    before, after = parsed['arguments_before'],raw['arguments_after']
    need(before.keys() == after.keys() and all(before[k] == after[k] or
         isinstance(before[k],float) and isinstance(after[k],float) and
         math.isnan(before[k]) and math.isnan(after[k]) for k in before), 'Argument mutation')
    return dict(temperature_K=temperature,cold=cold,z_bits=raw['z_bits'],gap_bits=raw['gap_bits'],
                iterations=int(rows[-1]),rows_sha256=hashlib.sha256('\n'.join(full_rows).encode()).hexdigest())


def inspect(output, qualified):
    expected = qualification(qualified)['parameters']
    arms = []
    for arm in ('original','cached'):
        folder = output/arm
        runtime(folder)
        need((folder/'SOLVER_SOURCE.jl').read_bytes() == (qualified/'SOLVER_SOURCE.jl').read_bytes(), 'Generated source changed')
        low,high = 4.,16.
        points = []
        for i in range(9):
            t = low if i == 0 else high if i == 1 else (low+high)/2
            record = point(folder/f'point-{i:02d}',t,i+1,expected)
            parsed=toml(folder/f'point-{i:02d}'/'parsed.toml')
            cache_selection(parsed['arguments_before'], arm)
            if i < 2:
                need(record['cold'] == (i == 0), 'Endpoints')
            elif record['cold']:
                low=t
            else:
                high=t
            points.append(record)
        need(high-low == .09375, 'Resolution')
        need(toml(folder/'BRACKET.toml')['bracket_K'] == [low,high], 'Bracket summary')
        arms.append(dict(points=points,bracket_K=[low,high]))
    need(arms[0] == arms[1], 'Original/cache results differ')
    return dict(accepted=True,bracket_K=arms[0]['bracket_K'],points=arms[0]['points'])


def cache_selection(arguments, arm):
    need(arguments.get('cache_scalar_phonons') is (arm == 'cached'), 'Wrong or missing public cache selection')


def complete_result(output, qualified):
    completion(output, 'benchmark', ('original','cached'))
    audit=inspect(output, qualified)
    baseline=json.loads((ROOT/'../decision-contract-v1/fresh-pair-001/AUDIT.json').read_text())
    need(audit == baseline, 'Historical numerical mismatch')
    return audit


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--qualification',type=Path)
    args=parser.parse_args()
    print(json.dumps(complete_result(args.output,args.qualification) if args.qualification else qualification(args.output),indent=2))
