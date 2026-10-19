"""Exactly one actual design action, no agent or training loop."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
from flux_pinning.physics import Config
from flux_pinning.environment import FluxPinningEnv

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
c = Config(**json.loads(Path('configs/clean.json').read_text()))
c = replace(c, currents_Jdp=[0., .3, .5, .8])
env = FluxPinningEnv(c, args.out, horizon=1)
env.reset(seed=0)
obs, reward, terminated, truncated, info = env.step(0)
assert obs['occupied'][0] == 1 and truncated and not terminated
report = json.dumps(dict(reward=reward, **info), indent=2)
(args.out / 'smoke.json').write_text(report + '\n')
print(report)
