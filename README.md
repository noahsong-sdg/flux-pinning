# Flux pinning, one physics experiment at a time

Start learning with [the Kramer-scaling notebook](lessons/01-kramer-scaling.ipynb): vortices, pinning, and critical current, using saved data and analytical experiments. [Running the lesson](lessons/README.md).

A small pyTDGL experiment and initial Gymnasium environment. **Review the physics
and convergence results before generating datasets or training anything.** No
surrogate, PPO training, or optimization comparison is included.

## Run

Python 3.11.11 was used on an Apple M5 / 32 GiB Mac. From this directory:

```sh
uv venv --python 3.11.11
uv pip sync --python .venv/bin/python requirements.lock
uv pip install --python .venv/bin/python --no-deps --no-build-isolation -e .
.venv/bin/python scripts/verify_quickstart.py --out results/my-quickstart
.venv/bin/python -m flux_pinning.sweep --config configs/clean.json --out results/my-clean
.venv/bin/python scripts/sensitivity.py reference --out results/my-reference
.venv/bin/python scripts/sensitivity.py mesh --out results/my-mesh
.venv/bin/python scripts/sensitivity.py timestep --out results/my-timestep
.venv/bin/python scripts/sensitivity.py duration --out results/my-duration
```

Output folders must be new: existing results are never overwritten. Use a fresh
`--out` path when repeating a command. Each sweep has a 600-second wall-time cap. Run cases sequentially
for useful timing. Ctrl-C aborts; incomplete runs produce `failure.json`, not scores.
No jobs run in the background after the command ends.

Read [RESULTS.md](RESULTS.md) for the measured result and limits. Start with
[physics.py](src/flux_pinning/physics.py), then [sweep.py](src/flux_pinning/sweep.py),
then [environment.py](src/flux_pinning/environment.py). Configuration is in
[configs/clean.json](configs/clean.json).

## What is being measured?

The configuration defines a rectangular **clean film**. Current flows along x,
from a full-width left contact to a full-width right contact. Two interior point
probes at x = ±8ξ, y = 0 measure μ(left) − μ(right). This excludes the immediate
contact region; it is not a terminal-to-terminal voltage or an experimental
four-wire contact model. Actual nearest-mesh probe positions are saved in the HDF5.

Each current starts independently with ψ = 1 in the interior, ψ = 0 at the normal
contacts, and μ = 0. Field and current are applied immediately. We discard the
first 200 τ0, then record 200 τ0. There is **no continuation** from the previous
current. Voltage is averaged with timestep weights; four equal-time block means
expose incomplete relaxation or slow voltage oscillations. They are not independent
samples and their spread is not a statistical confidence interval.

The operational critical current is the first crossing of |mean V| ≥ 0.02 V0.
We report adjacent sampled currents as a bracket, plus its midpoint and half-width
as **grid resolution**, not a fitted precision. A crossing that changes across time
blocks is flagged. Thresholds 0.01 and 0.04 V0 are also reported. None of these is
claimed to be a universal experimental criterion.

`points.json` contains both total current I in µA and J/Jdp. For this uniform
rectangle, the nominal volume-averaged current density is J = I/(width × thickness)
and sheet current density is K = I/width. Local current is nonuniform, especially
around defects; dividing by the remaining superconducting area is not our convention.
Jdp is evaluated directly as h/(6√3 π e μ0 λ² ξ), independently of pyTDGL's internal
current scale. The illustrative dimensional values are not a REBCO material fit.

## From solver to environment

1. The observation records which of 12 candidate disk sites are occupied, plus
   the remaining episode steps. `reset()` starts clean without a simulation.
2. An action toggles one radius-ξ disk. It changes ε from +1 to −1 locally,
   suppressing superconductivity without removing mesh cells or creating a hole.
3. `step()` calls the **same complete current sweep**, including equilibration,
   then returns the lower crossing bound Jc/Jdp as a conservative reward.
4. The full bracket, output path, and number of TDGL solves are in `info`.
   Failure, stale protocol, missing bracket, or inconsistent crossing raises an
   exception; it never returns a fabricated zero reward. Reset after a failure.
5. Episodes truncate after four actions. This is a small educational discrete
   action space, not the paper's continuous add/remove/move design space.

An explicit single step (several minutes, no training) is:

```python
import json
from pathlib import Path
from flux_pinning.physics import Config
from flux_pinning.environment import FluxPinningEnv
config = Config(**json.loads(Path('configs/clean.json').read_text()))
env = FluxPinningEnv(config, Path('results/manual-environment'))
observation, info = env.reset(seed=0)
observation, reward, terminated, truncated, info = env.step(0)
```

Choose the eventual defect budget/action space, independent versus continued
initialization, and acceptable convergence tolerance **before** comparing optimizers.
All competitors should share those choices and count all physics calls, including
surrogate-training data. Use multiple seeds and full-TDGL finalist re-evaluation.

## Checks and data

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m mypy src
.venv/bin/python -m build --no-isolation
```

Committed compressed NPZ traces retain every recorded voltage timestep, final ψ,
and the mesh. JSON retains configuration, means, thresholds, runtime and peak RSS.
Full HDF5 snapshots remain local and are ignored by Git; rerun to regenerate them.
To rebuild the teaching figure, run `.venv/bin/python scripts/plot_results.py`.
The local HDF5 current diagnostic is `.venv/bin/python scripts/check_current.py`.
The one-action integration check is `.venv/bin/python scripts/environment_smoke.py
--out results/my-environment`.

Dependency versions are frozen in `requirements.lock`; the small package uses no
external service. See [MODEL.md](MODEL.md) for assumptions and source checks, and
[THIRD_PARTY.md](THIRD_PARTY.md) for the upstream example's attribution.
