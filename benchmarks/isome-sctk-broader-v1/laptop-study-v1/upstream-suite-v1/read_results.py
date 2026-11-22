"""Read complete released-suite receipts; preserve failure and timeout state."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tomllib

ROOT=Path(__file__).resolve().parent
EXPECTED=[[9,10],[7,8],[7,8],[7,8],[9,10],[7,8]]


def need(test, message):
    if not test: raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arm(name):
    need(name in ('baseline','patched'), 'Unknown arm')
    for path,digest in json.loads((ROOT/'SOURCES.json').read_text()).items():
        need(sha(ROOT/path)==digest, 'Changed source: '+path)
    folder=ROOT/'results'/name
    host=json.loads((folder/'HOST.json').read_text())
    runtime=tomllib.loads((folder/'RUNTIME.toml').read_text())
    complete=tomllib.loads((folder/'COMPLETE.toml').read_text())
    need(host['accepted'] is True and host['returncode']==0 and host['cleanup_verified'] is True, 'Whole completion')
    need(host['elapsed_seconds']<1800, 'Deadline')
    need(host['pid']==runtime['pid'], 'PID binding')
    module=ROOT/name/'vendor/IsoME/src/IsoME.jl'
    testpath=ROOT/name/'vendor/IsoME/test/runtests.jl'
    need(runtime['module_path']==str(module.resolve()), 'Module path')
    need(runtime['module_sha256']==complete['module_sha256']==sha(module), 'Module source')
    need(runtime['test_sha256']==complete['test_sha256']==sha(testpath)==sha(ROOT/'released-runtests.jl'), 'Released suite source')
    need(runtime['driver_sha256']==sha(ROOT/'driver.jl'), 'Driver source')
    need(runtime['julia']=='1.10.10' and runtime['julia_threads']==runtime['blas_threads']==1, 'Runtime')
    need(runtime['cache_field_present'] is (name=='patched') and runtime['cache_default_false'] is True, 'Default cache path')
    command=host['command']
    need(command[1:6]==['--startup-file=no','--history-file=no','--compiled-modules=no','--color=no','--project='+str(ROOT/name/'env')], 'Julia command')
    need(command[6:]==[str(ROOT/'driver.jl'),name,str(folder)], 'Entrypoint')
    need(complete['passed'] is True and complete['test_counts']==[6,0,0,0,0,0,0,0], 'Six released assertions')
    console=(folder/'console.log').read_text()
    need(re.search(r'^IsoME\.jl\s*\|\s*6\s+6\s',console,re.M), 'Printed test summary')
    rows=re.findall(r'^\s*\|\s*\d+\s*\|.*$',console,re.M)
    need(bool(rows), 'Native iteration rows')
    # A suite assertion can pass even when its search swallowed an unconverged probe.
    failures=[term for term in ('Convergence not achieved within','Self energy became NaN',"Couldn't find a Tc!",'ERROR:') if term in console]
    return dict(suite_passed=True, expected_brackets_K=EXPECTED, iteration_rows=len(rows),
                iteration_rows_sha256=hashlib.sha256('\n'.join(rows).encode()).hexdigest(),
                numerical_health_passed=not failures, numerical_failure_markers=failures,
                elapsed_seconds=host['elapsed_seconds'], advisory_memory=host['advisory_memory'])


def compare():
    baseline,patched=arm('baseline'),arm('patched')
    need(baseline['iteration_rows']==patched['iteration_rows'] and baseline['iteration_rows_sha256']==patched['iteration_rows_sha256'], 'Printed iteration trajectories differ')
    return dict(compatible=True, baseline=baseline,patched=patched,
                numerical_health_passed=baseline['numerical_health_passed'] and patched['numerical_health_passed'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('baseline','patched','compare'))
    mode=parser.parse_args().mode
    print(json.dumps(compare() if mode=='compare' else arm(mode),indent=2))
