# Flux pinning, one physics experiment at a time

> **Scope:** This repository hosts (1) the `flux_pinning` pyTDGL simulation package (`src/`, `configs/`, `results/`, `lessons/`, `tests/`) and (2) the IsoME vs. native SCTK superconductivity benchmark campaign (`benchmarks/isome-sctk-broader-v1/`).
> Active microscopic SRF/Meissner/Born stability research lives in the sibling [`sc-dft-exp`](../sc-dft-exp/README.md) repository.

## Current work: 25 November 2026

The active project compares IsoME and native SCTK calculations. Start with
[the technical brief](benchmarks/isome-sctk-broader-v1/TECHNICAL_BRIEF.md).
The six-material study is incomplete. A passing operator action is not an
accepted transition-temperature bracket.

For current receipt status, run this read-only command from the repository root:

```sh
python3 -B benchmarks/isome-sctk-broader-v1/code-fixes-v1/status-v6/status.py \
  benchmarks/isome-sctk-broader-v1/code-fixes-v1/status-v6/captured-transition-001.json
```

The command starts no solver. The explicit manifest includes the verified
captured stage 21, both failed attempts and their costs. See [its evidence checks and limits](benchmarks/isome-sctk-broader-v1/code-fixes-v1/status-v6/README.md).
The [fixed-input scalar IsoME recipe](benchmarks/isome-sctk-broader-v1/laptop-study-v1/contribution-recipe-v1/release-candidate/README.md)
is a separate private package. It is not a general six-material native solver.
The installed `flux-sweep` command belongs to the earlier TDGL study.

Current SCTK work runs natively on macOS. The dated VM instructions below
describe earlier studies. They do not impose a VM requirement on current work.
Keep each study's inputs, criteria, failed outputs and resource limits intact.

## Earlier study records

**2026-11-08 analytical transport benchmark COMPLETE:** all16 manufactured
potential cases/92 frozen screens passed independent fresh-VM reconstruction.
Largest probe error1.48e-6 raw units (limit1e-4); changing only cell areas altered
Neumann potentials by≤9.14e-15. The exact-tiling gate remains failed, but was an
overly restrictive proxy for these static voltage tests. Nonlinear TDGL, Jc,
defect ranking and PPO remain unqualified; zero new TDGL integrations ran.
See [results, plot and reproducibility evidence](benchmarks/analytical-transport/RESULTS.md).

**2026-11-08 width-transfer pilot closed at preflight:** a bounded canonical
clean/bulk/edge comparison is prepared, but all four proposed meshes fail a new
strict area-partition check. Independent geometry audit reproduced it;137
software tests, typecheck, build and dependency checks pass. No new TDGL
integrations ran. The area tolerance is not a calibrated voltage-error bound;
this neither proves a pyTDGL bug nor invalidates the paper. See
[outcome and limitations](benchmarks/edge-transfer/RESULTS.md) and
[independent critique](benchmarks/edge-transfer/GEOMETRY_FINAL_REVIEW.md).

**2026-11-08 sampled-threshold study CLOSED:** all12 registered solves passed
independent integrity checks, but29/64 frozen scientific screens failed.
Active timestep and primary mesh/time controls passed; temporal instability
prevented accepted Jc brackets or an improvement ratio. This fails our stricter
qualification, not a disproof of the paper. Runtime57.65min across two bounded
batches; output69.22MiB. No further simulations or physical optimization follow.
See [results and all-window plot](benchmarks/paper-reproduction/THRESHOLD_VALIDATION_RESULTS.md)
and [independent review](benchmarks/paper-reproduction/THRESHOLD_FINAL_REVIEW.md).

**2026-11-08 current status:** the registered six-solve fixed-current test
passed all28 frozen screens and independent fresh-VM raw-data checks in17.28min,
using26.76MiB. This validates the scoped clean/defect voltage contrast at9.375µA,
not Jc or the paper's15x improvement. The clean timestep-cap control was inactive.
See [physical results](benchmarks/paper-reproduction/FIXED_CURRENT_VALIDATION_RESULTS.md).

**Optimizer software verified:** random search, evolution and minimal PPO ran
five seeds each with64 counted synthetic queries:960 total, zero TDGL solves.
98 targeted tests, typecheck, build and dependency checks pass; original search
ledgers are unchanged after the provenance-reporting fix. This is a synthetic
software check, not a physical optimizer result. A qualified current-threshold
evaluator and a finite total solve budget remain prerequisites. See
[results and commands](benchmarks/paper-reproduction/OPTIMIZER_BENCHMARK_RESULTS.md).
The entries below retain the history of earlier studies and gates.

**Saved clean/defect comparison:** a low-voltage contrast at9.375uA survives
three diagnostic time blocks, but the apparent37% threshold-current gain is
unresolved: onset classifications and sampled ordering depend on window.
59 tests/typecheck/build pass; no new simulations. A six-attempt fixed-current
validation is scientifically preregistered, with execution still gated. See
[analysis and plot](benchmarks/paper-reproduction/SAVED_PAIR_RESULTS.md) and
[prospective protocol](benchmarks/paper-reproduction/FIXED_CURRENT_VALIDATION_PROTOCOL.md).

**Artifact recovery closed:** refreshed public history, branches, releases,
tags/issues/PRs and the arXiv source archive supply no missing validation logs
or exact Figure 3 layout bundle. No simulations ran. An unsent local artifact
request is ready; see [evidence and next gate](benchmarks/paper-reproduction/EVIDENCE_RECOVERY.md).

**Offline label diagnosis complete:** the released evaluator's stale-current
bug is verified, but correcting it alone recovers neither mismatched defect
label using saved voltages. Coarse-mesh decisions and the unconditional seventh
iteration return remain alternative mechanisms; historical traces are missing.
Independent review and 53 selected tests/typecheck/build pass. No new simulations
or criterion changes. See [diagnosis](benchmarks/paper-reproduction/LABEL_MISMATCH_DIAGNOSIS.md)
and [independent review](benchmarks/paper-reproduction/LABEL_MISMATCH_REVIEW.md).

**Registered three-layout replay COMPLETE:** all27 solves finished in25.08min
with68.26MiB of output. Independent fresh-VM audit verifies all59 file hashes,
traces, current pairing and search brackets. Only1/3 released labels is included:
clean yes; both defect-layout labels no. Physics criteria and limits stayed fixed.
No PPO ran. See [results and plot](benchmarks/paper-reproduction/RELEASED_LAYOUT_RETRY_RESULTS.md)
and [independent review](benchmarks/paper-reproduction/RELEASED_LAYOUT_RETRY_RESULTS_REVIEW.md).

**Storage-only retry registered, not executed:** the total allowance is now
320MiB, retaining two64MiB temporary slots and8MiB metadata headroom. All27
distinct longest-trace records fit; the stronger allocation test reaches
293.23MiB. Independent review and46 tests/typecheck/build pass. Physics settings,
3300-second deadline and27 attempts are unchanged. See
[results](benchmarks/paper-reproduction/STORAGE_RESERVATION_RESULTS.md) and
[prospective retry](benchmarks/paper-reproduction/RELEASED_LAYOUT_RETRY_PROTOCOL.md).

**Offline replay-storage update:** sharing geometry and lossless compression
preserve the three saved traces/final fields exactly and reduce their HDF5 bundle
to9.17MiB. The distinct longest-trace stress fails the unchanged storage admission
rule before point22 of27. No retry is preregistered and no new simulations ran.
See [results and independent review](benchmarks/paper-reproduction/SHARED_STORAGE_RESULTS.md).

**2026-11-07 released-artifact audit:** the existing public release is pinned and
inspected:400 labels, source/data radius mismatch, and a demonstrated bisection
current/voltage association bug. Exact Figure3 finalist layouts and backend
provenance remain missing. Three released-data replay candidates are saved;
their labels are unvalidated. No simulations or training ran. See
[audit and protocol comparison](benchmarks/paper-reproduction/AUTHOR_RELEASE_AUDIT.md).

**2026-11-07 bounded study CLOSED:** the remaining intermediate-mesh arm finished
in40.82minutes and passed the frozen cycle protocol (mean0.02102964V0).
The finer-mesh record still fails qualification; .02V0 remains unresolved.
Five-case analysis and independent numerical audit are complete. Mesh sensitivity
remains, so no validated Jc, defect scores or PPO follows. See
[closeout and plot](benchmarks/paper-reproduction/MODULATION_FINAL_RESULTS.md).
No automatic further physics or validation runs.

**2026-11-07 return to physics:** one fresh .35xi/.0075tau0 clean-film attempt
completed inside3500seconds including pre-exit checks. The FIRST fresh reader
verified all3930 frames, but every frozen window failed selection. No accepted
mean or Jc; defects/PPO stay blocked. See [result and plot](benchmarks/paper-reproduction/MODULATION_RESUME_RESULTS.md).
The intermediate arm subsequently completed; see the bounded-study closeout
above. No automatic further validation runs.

**2026-11-07 storage closeout:** the production-count replay and FIRST fresh-VM
reader passed all23684+17 dataset checks with stable hashes. Original failure and
250 sealed inputs remain preserved. Corruption was not reproduced; no causal fix
is established. Retrospective forensics is closed at this bounded result. Return
to the clean-film mesh/timestep comparison with integrity gates; defects/PPO stay
blocked. See [results](benchmarks/paper-reproduction/PRODUCTION_REPLAY_RESULTS.md)
and [one-attempt execution addendum](benchmarks/paper-reproduction/MODULATION_RESUME.md).

**Window/cycle candidate:** a locally preregistered 10,000-trial known-signal test
passed its declared accuracy/abstention gates, with independent audit. It retains
harmonic-control false rejections and accepts an approximate quasiperiodic repeat;
this does not establish stationarity or qualify TDGL/Jc. No new physics runs.
See [results and limitations](benchmarks/paper-reproduction/WINDOW_CYCLE_RESULTS.md).

**Saved-field diagnosis:** the failed 0.375 Jdp test selected a poorly fitting
490-tau0 discovery lag; later fields favor roughly 590–595 tau0 within the
original search range. This exploratory finding preserves the original failure
and all mean/Jc gates. No new TDGL solves. See the
[diagnosis](benchmarks/paper-reproduction/DENSE_DIAGNOSIS.md) and independent review.

**Dense-snapshot test, 2026-11-06:** two preregistered clean-film solves completed
in24.9minutes. Frozen analysis finds spatial/voltage recurrence at0.45 Jdp;
0.375 Jdp remains unresolved. Independent audit passed all4416 frames. The existing
mean-voltage gate remains failed; no defect comparisons or PPO are qualified.
See [bounded test and evidence](benchmarks/paper-reproduction/DENSE_RESULTS.md).

**Saved spatial fields:** all391 retained frames were inspected without new solves.
Localized cores and changing configurations accompany the voltage dynamics, but
sparse cadence prevents a unique mechanism or vortex-path claim. The frozen gate
remains failed. See [spatial diagnosis](benchmarks/paper-reproduction/SPATIAL_RESULTS.md)
and its independent review.

**2026-11-06 saved-trace diagnosis:** late oscillations persist at0.45 Jdp;
0.375 Jdp still changes its burst envelope and mean. The frozen mean-voltage gate
remains failed. No new TDGL solves, defect comparisons or PPO. See the
[diagnosis and reproducible analysis](benchmarks/paper-reproduction/SLOW_DYNAMICS.md)
and its independent review.

**2026-11-05 status:** the irradiation-analysis branch is closed at the user's
request. Its applicability audit found insufficient evidence for calibrated
experimental uncertainties or a heating/permanent-damage decomposition. Code,
data and failed gates are preserved; no further irradiation runs are planned.
See [closeout and reopening conditions](benchmarks/irradiation-raw-controls/CLOSEOUT.md).
The original simulated optimization question has now been explicitly reopened:
first reproduce the paper's improvement, then compare PPO with simpler optimizers
under equal total TDGL budgets. Start with the bounded
[reproduction protocol](benchmarks/paper-reproduction/PROTOCOL.md).
The irradiation closure remains in effect.

**Storage cleanup, 2026-11-05:** reported project size19.1 →6.3GiB after removing
verified scratch duplicates. Canonical data and the active reproduction stage
were preserved. See [audit and restoration map](benchmarks/storage-cleanup/README.md).

**2026-10-29 correction:** we found and locally repaired an upstream pyTDGL 0.9.0
voltage-normalization inconsistency. Start with the [isolated physical-validation
commands and results](benchmarks/physics-validation/README.md). The main sweep now
requires that explicit backend patch and rejects old normalization protocols;
historical outputs remain preserved with a [correction note](RESULTS.md).
The main package's [Linux setup and verification](benchmarks/physics-validation/PACKAGE_INTEGRATION.md)
records 24 passing tests, type checks, builds and the exact tested snapshot.
The commands below record the original guest environment. That historical
environment used `safe-dev` and applied
`benchmarks/physics-validation/apply_solver_patch.py` inside the guest.
Do not execute the old host `.venv` as if it were the validated environment.
Current native SCTK instructions are linked at the top of this page.

Start learning with [the Kramer-scaling notebook](lessons/01-kramer-scaling.ipynb): vortices, pinning, and critical current, using saved data and analytical experiments. [Running the lesson](lessons/README.md).

A small pyTDGL experiment and initial Gymnasium environment. **Review the physics and convergence results before generating datasets or training anything.** No physical surrogate training, PPO training, or optimizer comparison is included; the synthetic software check is described above.

## Run

Python 3.11.11 was used on an Apple M5 / 32 GiB Mac. The following are **guest
commands**, run from the copied project via `safe-dev run -- COMMAND`; dependency
downloads require `run --online`. Do not initialize or replace the retained
research volume. These historical examples are not authorization to rerun
unqualified physics:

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

Output folders must be new: existing results are never overwritten. Use a fresh `--out` path when repeating a command. Each sweep has a 600-second wall-time cap. Run cases sequentially for useful timing. Ctrl-C aborts; incomplete runs produce `failure.json`, not scores. No jobs run in the background after the command ends.

Read [RESULTS.md](RESULTS.md) for the measured result and limits. Start with [physics.py](src/flux_pinning/physics.py), then [sweep.py](src/flux_pinning/sweep.py), then [environment.py](src/flux_pinning/environment.py). Configuration is in [configs/clean.json](configs/clean.json).

## What is being measured?

The configuration defines a rectangular **clean film**. Current flows along x, from a full-width left contact to a full-width right contact. Two interior point probes at x = ±8ξ, y = 0 measure μ(left) − μ(right). This excludes the immediate contact region; it is not a terminal-to-terminal voltage or an experimental four-wire contact model. Actual nearest-mesh probe positions are saved in the HDF5.

Each current starts independently with ψ = 1 in the interior, ψ = 0 at the normal contacts, and μ = 0. Field and current are applied immediately. We discard the first 200 τ0, then record 200 τ0. There is **no continuation** from the previous current. Voltage is averaged with timestep weights; four equal-time block means expose incomplete relaxation or slow voltage oscillations. They are not independent samples and their spread is not a statistical confidence interval.

The operational critical current is the first crossing of |mean V| ≥ 0.02 V0. We report adjacent sampled currents as a bracket, plus its midpoint and half-width as **grid resolution**, not a fitted precision. A crossing that changes across time blocks is flagged. Thresholds 0.01 and 0.04 V0 are also reported. None of these is claimed to be a universal experimental criterion.

`points.json` contains both total current I in µA and J/Jdp. For this uniform rectangle, the nominal volume-averaged current density is J = I/(width × thickness) and sheet current density is K = I/width. Local current is nonuniform, especially around defects; dividing by the remaining superconducting area is not our convention. Jdp is evaluated directly as h/(6√3 π e μ0 λ² ξ), independently of pyTDGL's internal current scale. The illustrative dimensional values are not a REBCO material fit.

## From solver to environment

1. The observation records which of 12 candidate disk sites are occupied, plus the remaining episode steps. `reset()` starts clean without a simulation.
2. An action toggles one radius-ξ disk. It changes ε from +1 to −1 locally, suppressing superconductivity without removing mesh cells or creating a hole.
3. `step()` calls the **same complete current sweep**, including equilibration, then returns the lower crossing bound Jc/Jdp as a conservative reward.
4. The full bracket, output path, and number of TDGL solves are in `info`. Failure, stale protocol, missing bracket, or inconsistent crossing raises an exception; it never returns a fabricated zero reward. Reset after a failure.
5. Episodes truncate after four actions. This is a small educational discrete action space, not the paper's continuous add/remove/move design space.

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

Choose the eventual defect budget/action space, independent versus continued initialization, and acceptable convergence tolerance **before** comparing optimizers. All competitors should share those choices and count all physics calls, including surrogate-training data. Use multiple seeds and full-TDGL finalist re-evaluation.

## Checks and data

These are also guest commands, executed through `safe-dev`:

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m mypy src
.venv/bin/python -m build --no-isolation
```

Committed compressed NPZ traces retain every recorded voltage timestep, final ψ, and the mesh. JSON retains configuration, means, thresholds, runtime and peak RSS. Full HDF5 snapshots remain local and are ignored by Git; rerun to regenerate them. To rebuild the teaching figure, run `.venv/bin/python scripts/plot_results.py`. The local HDF5 current diagnostic is `.venv/bin/python scripts/check_current.py`. The one-action integration check is `.venv/bin/python scripts/environment_smoke.py --out results/my-environment`.

Dependency versions are frozen in `requirements.lock`; the small package uses no external service. See [MODEL.md](MODEL.md) for assumptions and source checks, and [THIRD_PARTY.md](THIRD_PARTY.md) for the upstream example's attribution.

## Irradiation measurement audit

The [irradiation reproduction](benchmarks/directions-audit/EXTENSION_RESULTS.md) reproduces 709 archived I–V fits and separates observed post-exposure loss, annealing recovery, and reversible voltage changes. Its [independent review](benchmarks/directions-audit/IRRADIATION_REVIEW.md) explains why these observations do not identify permanent damage. The separate [heating-control audit](benchmarks/irradiation-literature/README.md) now reproduces all 654 normalized values after [correcting our slope-model assumption](benchmarks/irradiation-literature/NORMALIZATION_RESOLUTION.md). Run these standalone audits using their recorded dependencies and `safe-dev` instructions.

The [raw-control inventory](benchmarks/irradiation-raw-controls/README.md) traces the released f37 curves and beam-current logs, preserves duplicate identities and timestamp problems, and identifies candidate additional baselines. Its raw plots do not assign beam state or estimate permanent damage.

The [clock and baseline analysis](benchmarks/irradiation-raw-controls/BASELINE_RESULTS.md) checks relay timing and clean monitor intervals, then quantifies conditional sensitivity to nearby reference curves. The [recovered fitter](benchmarks/irradiation-raw-controls/RECOVERED_FIT_RESULTS.md) subsequently resolved numerical reproduction. The [final applicability audit](benchmarks/irradiation-raw-controls/APPLICABILITY_AUDIT.md) and [independent review](benchmarks/irradiation-raw-controls/APPLICABILITY_REVIEW.md) explain the remaining experimental-identification gaps and STOP decision.
