# First experiment — 2026-10-19

**Correction dated 2026-10-29:** this page and its saved data describe the
historical, unpatched run. Its dimensional voltage metadata used pyTDGL 0.9.0's
incorrect scale, four times the consistent value. Raw dimensionless traces,
imposed currents and the sampled crossing below are preserved, not relabeled as
freshly validated results. The numeric 0.02 threshold now corresponds to about
32.7 µV, rather than 131 µV, for these parameters. New sweeps use a different
protocol and reject these old summaries as environment scores.

See the [fresh normal-state and quickstart validation](benchmarks/physics-validation/README.md).
It resolves normalization and current reconstruction; it does not rerun or certify
the full superconducting sweep below. Reloading old HDF5 with a patched backend
can change derived dimensional quantities, so retain the original backend provenance.

Connecting lines are visual guides, not fitted transitions.

The plot demonstrates a current-dependent dissipative response of one idealized
clean film. It does **not** demonstrate improved pinning, an advantage for RL,
a manufactured-tape current density, or an exact reproduction of the MIT paper.

![Current–voltage curve and numerical sensitivity](results/overview.png)

## Estimate and limits

The eight-point sweep brackets the 0.02 V0 crossing at 0.3–0.4 Jdp. Refining the
current spacing near onset gives **0.35–0.40 Jdp = 35.28–40.32 µA**. The midpoint
is 37.80 µA with a ±2.52 µA *sampling half-width*, not a statistical uncertainty.
The nominal density bracket is **2.21–2.52 × 10⁹ A/m²** for the illustrative
cross-section. Threshold choice, mesh error, initialization and relaxation add
systematic uncertainty that this half-width does not include.

The short reference at 0.4 Jdp has block means spanning 0.015–0.115 V0: one block
falls below threshold. It therefore fails the environment's crossing-consistency
check. Increasing discarded and measured duration from 200+200 to 600+600 τ0
reduces the mean from 0.05879 to 0.05606 V0; its four block means are all above
0.02 V0 (range 0.0436–0.0731). This is evidence for a persistent dissipative
response, not proof of infinite-time convergence.

| Case | Mean V/V0 at 0.4 Jdp | At 0.45 Jdp | Crossing blocks consistent? | Runtime (s) |
|---|---:|---:|---|---:|
| reference | 0.058792 | 0.075628 | no | 172.5 |
| mesh | 0.060300 | 0.074258 | no | 392.9 |
| timestep | 0.058788 | 0.075640 | no | 493.6 |
| duration | 0.056063 | 0.084315 | yes | 432.5 |

Mesh: ξ/2 → 0.35ξ (7,168 → 14,280 sites). Timestep cap: 0.1 → 0.0025 τ0.
Duration: 200+200 → 600+600 τ0. All three voltage thresholds (0.01, 0.02,
0.04 V0) produce the same sampled bracket in all four cases. This only rules
out changes large enough to move the crossing to a different sampled interval.
Longer duration changes mean voltage at 0.45 Jdp by about 11.5%, so voltage
values themselves should not be treated as fully converged.


These are one-factor checks, not a joint mesh/time convergence study. All runs
start independently. A continuation/down-sweep comparison, longer runs on the
fine mesh, closer current spacing, more probe positions and larger domains remain
open. No defect comparisons or claims about the pinning mechanism follow from
this clean-film curve alone.

## Validation and corrections

- The unmodified scientific setup of the upstream zero-field weak-link example
  completed: integrated current 12.0665 µA for a 12 µA input (0.55% difference,
  within the declared 3% sanity tolerance). Duration 20.64 s; peak RSS 230 MiB.
- On our rectangle, current integrals at three cuts and two path resolutions
  differ from applied current by up to 3.12%. A strict 3% check at the central
  high-current cut initially failed. With 4,001 path samples that cut differs by
  2.80%; variation between cuts persists. Interpolation/mesh error is a plausible
  explanation, not an established diagnosis. See `current-conservation.json`.
- A development normalization error used 2/(3√3) times pyTDGL's K0/d for Jdp,
  overlooking its factor-four convention. In simple terms, current labels were
  four times too small. Computing the paper's formula directly from constants
  fixes the source of the ambiguity; a separate SI-formula regression test checks
  the result. The erroneous diagnostic run is excluded from published results.
- Mesh-edge metadata initially labeled internal ξ coordinates as µm. Using
  `device.edge_lengths` fixes this at the API boundary without changing physics.
  A regression checks the conversion. The clean result's metadata was corrected
  explicitly; its voltage traces were unchanged. Stale normalization summaries
  are rejected by the environment rather than silently reused.

## Cost on this laptop

Apple M5, 10 CPU cores, 32 GiB RAM; CPU/SuperLU, no GPU. The complete eight-point
sweep took **238.3 s (3m58s)** from mesh creation through analysis, excluding
Python imports and plotting. Peak process RSS was **216 MiB**. It includes about
11 seconds overlapping an interrupted check, so treat it as an approximate
interactive-laptop measurement. The sensitivity checks ran concurrently and are
not isolated performance benchmarks.

At this measured cost, 10 layouts require roughly **40 minutes**, 50 about
**3.3 hours**, and 3,000 about **199 hours / 8.3 days** for short eight-point sweeps,
serially and without failures or extra validation. Tripling both time windows
would roughly triple integration work; actual cost depends strongly on layout
and current. This is a planning estimate, not a throughput guarantee. A later
10–20 layout pilot is reasonable; a thousands-layout dataset is not a casual
laptop run. Nothing of that scale was launched.

The measured full sweep occupies 87.7 MB locally including HDF5, versus 4.12 MB
for compressed traces and mesh. At the same size, 3,000 layouts would occupy
about 263 GB or 12.4 GB respectively; these are linear estimates, not storage limits.

## Checks and review boundary

`python -m pytest -q`: 20 tests passed. `python -m mypy src`: passed.
`python -m build --no-isolation`: wheel and sdist built successfully. The exact
interpreter was `.venv/bin/python`; see README for commands. Tests cover units,
mesh/probe placement, averaging, censoring, invalid/incomplete data, environment
state transitions, failures and stale pre-correction summaries.

The real environment smoke check toggled one disk, ran four TDGL current points,
and returned reward 0.3 with bracket [0.3, 0.5] Jdp. This verifies the connection,
not defect improvement; its current grid is deliberately coarse.

Review the initialization protocol, desired voltage/field criterion, and acceptable
convergence tolerance before defining the optimizer benchmark. No dataset generation,
surrogate fitting, or RL training was performed.
