"""One bounded test of the separate opt-in patch; no material study."""
import importlib.util
import json
import os
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
pins = json.loads((ROOT / 'TEST_SOURCES.json').read_text())
def preflight():
    import hashlib
    for name,digest in pins.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed test source: ' + name)
preflight()
p = ROOT.parents[1] / 'portable-nb-v1/supervise.py' 
spec = importlib.util.spec_from_file_location('external_supervisor', p)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
b = Path('/Users/noahs/omega/nb-portable-check-v1')
observer = s.load('clock_observer', b / 'isome-reference/run_reference.py')
cleanup = s.load('owned_cleanup', b / 'portable-kernel/run.py')
os.environ.update(JULIA_DEPOT_PATH='/Users/noahs/omega/nb-portable-check-v1-depot',
    JULIA_LOAD_PATH='@:@stdlib',JULIA_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
    JULIA_PKG_OFFLINE='true',JULIA_PKG_PRECOMPILE_AUTO='0',GKSwstype='100')
result = ROOT / 'test-001'
result.mkdir(exist_ok=False)
command=['/Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia',
    '--startup-file=no','--history-file=no','--compiled-modules=no',
    '--project='+str(ROOT/'env'),str(ROOT/'tests.jl')]
receipt=s.execute(command,result,result/'supervisor',180,observer,cleanup,preflight)
print(json.dumps(receipt,indent=2))
sys.exit(0 if receipt['accepted'] else 1)
