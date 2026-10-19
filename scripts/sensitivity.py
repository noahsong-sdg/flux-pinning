"""One-factor checks at low currents; each run retains its complete configuration."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
from flux_pinning.physics import Config
from flux_pinning.sweep import run

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('case', choices=['reference', 'mesh', 'timestep', 'duration'])
parser.add_argument('--out', type=Path)
args = parser.parse_args()
c = Config(**json.loads(Path('configs/clean.json').read_text()))
c = replace(c, currents_Jdp=[0., .35, .4, .45])
changes = {'reference': {}, 'mesh': {'mesh_edge_xi': .35},
           'timestep': {'dt_max': .0025},
           'duration': {'skip_time': 600., 'solve_time': 600.}}
run(replace(c, **changes[args.case]), args.out or Path('results') / args.case)
