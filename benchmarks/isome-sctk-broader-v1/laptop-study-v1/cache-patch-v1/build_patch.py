"""Build an exclusive candidate and ordinary git-compatible source patch."""
import difflib
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'current-scalar-v1'


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Changed patch anchor: ' + old)
    return text.replace(old, new, 1)


def main():
    for name, digest in json.loads((BASE / 'SOURCES.json').read_text()).items():
        if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Changed frozen source: ' + name)
    target = ROOT / 'vendor/IsoME'
    target.mkdir(parents=True, exist_ok=False)
    for name in ('Project.toml', 'LICENSE'):
        shutil.copyfile(BASE / 'vendor/IsoME' / name, target / name)
    shutil.copytree(BASE / 'vendor/IsoME/src', target / 'src')
    shutil.copytree(BASE / 'env', ROOT / 'env')
    cache = (BASE / 'cached_kernel.jl').read_text().replace('IsoME.kb', 'kb')
    (target / 'src/ScalarPhononCache.jl').write_text(cache)
    p = target / 'src/IsoME.jl'
    text = replace_once(p.read_text(), '    sparseSamplingTemp::Float64             = 2.0',
        '    # Opt-in: dense scalar imaginary-axis cache; retained memory is about 16n^2 bytes.\n'
        '    cache_scalar_phonons::Bool             = false\n'
        '    sparseSamplingTemp::Float64             = 2.0')
    p.write_text(replace_once(text, 'include("EliashbergEq.jl")',
                             'include("EliashbergEq.jl")\ninclude("ScalarPhononCache.jl")'))
    p = target / 'src/TcSearch.jl'
    text = replace_once(p.read_text(), '    # active output table',
        '    if inp.cache_scalar_phonons\n'
        '        cDOS_flag == 1 && include_Weep == 0 && itemp >= sparseSamplingTemp ||\n'
        '            throw(ArgumentError("Scalar phonon cache requires constant DOS, scalar Coulomb, and uniform sampling"))\n'
        '    end\n\n    # active output table')
    anchor = '    lambdai = calcLambda(itemp, M, a2f_omega_fine, a2f_fine)'
    text = replace_once(text, anchor, anchor + '\n    phonon_cache = inp.cache_scalar_phonons ?\n        ScalarPhononCache(Float64(itemp), wsi, lambdai) : nothing')
    anchor = '                new_data = eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, deltaip, muc_ME, wgCoulomb)'
    p.write_text(replace_once(text, anchor,
        '                new_data = phonon_cache === nothing ?\n'
        '                    eliashberg_eqn(itemp, nsiw, wsi, ind_mat_freq, sparse_sampling_flag, lambdai, deltaip, muc_ME, wgCoulomb) :\n'
        '                    cached_scalar(phonon_cache, deltaip, muc_ME, wgCoulomb)'))
    p = target / 'src/realAxisSolver.jl'
    p.write_text(replace_once(p.read_text(), 'function RealAxisSolver(inp::arguments)',
        'function RealAxisSolver(inp::arguments)\n'
        '    inp.cache_scalar_phonons && throw(ArgumentError("Scalar phonon cache is supported only on the imaginary axis"))'))
    tests = target / 'test'
    tests.mkdir()
    original_tests = (ROOT / 'upstream-runtests.jl').read_text()
    blob = original_tests.encode()
    if hashlib.sha1(b'blob ' + str(len(blob)).encode() + b'\0' + blob).hexdigest() != '4ca62b402732b549a74de5a22acd5c53f5f6de5e':
        raise ValueError('Changed upstream tests')
    (tests / 'runtests.jl').write_text(original_tests + '\ninclude("scalar_cache.jl")\n')
    shutil.copyfile(ROOT / 'regression.jl', tests / 'scalar_cache.jl')
    patch = []
    for name in ('src/IsoME.jl', 'src/TcSearch.jl', 'src/realAxisSolver.jl', 'src/ScalarPhononCache.jl', 'test/runtests.jl', 'test/scalar_cache.jl'):
        old = BASE / 'vendor/IsoME' / name
        patch.extend(difflib.unified_diff(old.read_text().splitlines(True) if old.exists() else original_tests.splitlines(True) if name == 'test/runtests.jl' else [],
            (target / name).read_text().splitlines(True),
            fromfile='a/' + name if old.exists() or name == 'test/runtests.jl' else '/dev/null', tofile='b/' + name))
    (ROOT / 'scalar-cache.patch').write_text(''.join(patch))
    print(json.dumps({'candidate': str(target), 'changed_source_files': 4, 'changed_test_files': 2}))


if __name__ == '__main__':
    main()
