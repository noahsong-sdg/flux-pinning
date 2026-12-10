# Modeling choices and source checks — 2026-10-19

**Normalization correction, 2026-10-29:** the original pyTDGL 0.9.0 dimensional
voltage scale was four times too large. The [normal-state validation](benchmarks/physics-validation/README.md)
documents the derived local backend repair and fresh checks. The main sweep now
rejects inconsistent current/voltage scales before solving. This does not calibrate
the model to REBCO or validate superconducting depairing and vortex dynamics.

## Implemented baseline

| Quantity | Value / assumption |
|---|---|
| Coherence length ξ | 0.1 µm, illustrative scale |
| λ, thickness | 4ξ = 0.4 µm; 0.1ξ = 0.01 µm |
| Film | 32ξ × 16ξ = 3.2 × 1.6 µm; no defects |
| Applied field | +0.1 Bc2 perpendicular; Bc2 = Φ0/(2πξ²) |
| Conductivity σ | 1 S/µm = 10⁶ S/m; illustrative, not measured |
| Dynamics | generalized TDGL, u = 5.79, γ = 1, ε = +1 |
| Contacts | normal metal, ψ = 0; equal/opposite total currents |
| Other edges | insulating covariant Neumann ψ; zero normal potential gradient |
| Mesh | triangular finite volume, requested edge ≤ ξ/2, no smoothing |
| Integration | pyTDGL adaptive stepping, dt_init = 10⁻⁶, dt_max = 0.1 τ0 |
| Screening | off; λ²/d = 160ξ exceeds film dimensions |
| Omitted physics | thermal noise, heating, 3D vortex bending, anisotropy, tape microstructure |

pyTDGL stores mesh coordinates in ξ units even when geometry inputs use µm;
`device.edge_lengths` supplies dimensional lengths. The raw mesh uses `sites_xi`.
The corrected scales are V0 = ξ²Bc2/(μ0σλ²), τ0 = μ0σλ² and
K0 = ξBc2 d/(μ0λ²), so V0 τ0 = Φ0/(2π). Upstream's extra four in K0 was
compensated at the current input and approximately in current reconstruction,
but not in voltage conversion. The local patch corrects those together.
Jdp remains computed from fundamental constants; its value and imposed currents
do not change. Tests independently check Jdp, I = J × width × thickness and the
current/voltage scale identities.

This is an idealized thin, dirty, near-Tc TDGL model. Choosing ε = 1 does not
establish an actual operating temperature for a real material. Dimensional currents
and voltages are illustrative scalings. Point probes, edge barriers, finite sample
size and initial vortex configuration can all influence the apparent onset.

## Reference comparison

The [MIT paper, v1](https://arxiv.org/html/2510.22424v1) uses the same film aspect
ratio, λ/ξ, d/ξ, field, γ and metallic-inclusion ε values. Our probe
positions and time windows are explicit choices, not verified matches. We use a
sampled sweep instead of bisection, start with a clean film, and have no trained
surrogate or PPO implementation. The 15× claim compares to a random initial
layout; it does not establish optimizer superiority under equal total budgets.

**2026-11-05 threshold clarification:** the paper prints V0 with a factor four,
whereas our corrected natural voltage scale omits it. Raw dimensionless threshold
0.02 preserves the likely original computational criterion because the unscreened
dimensionless dynamics are unchanged; 0.08 in corrected units preserves the
paper's printed dimensional threshold. Author code is needed to settle intent.
The reproduction protocol records both conventions separately rather than
silently changing the existing evaluator or claiming dimensional equivalence.

The [arXiv record](https://arxiv.org/abs/2510.22424) listed only v1 on this check.
The [MIT group publication list](https://qm.mit.edu/publications/) still listed
it as submitted. Web searches by paper ID/title and GitHub repository searches
for `2510.22424` and `superconductor reinforcement learning` found no identifiable
author PPO/surrogate release. This is a limited search, not proof none exists.

The [2019 evolutionary study](https://arxiv.org/pdf/1904.11120) already optimizes
pinning landscapes and considers changing fields and imperfections. Robustness
alone is not a novelty claim. A later fixed-layout field-range objective must be
distinguished from independently redesigning at every field; fabrication errors
need measured tolerances or clearly labeled sensitivity assumptions.

The [pyTDGL background](https://py-tdgl.readthedocs.io/en/latest/background.html)
and installed 0.9.0 source were checked for boundaries, units, default initialization,
current conversion and time-weighted voltage. The
[quickstart](https://py-tdgl.readthedocs.io/en/latest/notebooks/quickstart.html)
provides the independent weak-link validation. Agreement with its integrated
current is a solver/workflow sanity check, not a full validation of vortex dynamics
or reproduction of the MIT study.

With the corrected scales, 0.02 V0 is about 32.7 µV across a nominal 1.6 µm
probe separation (about 20.5 V/m). The earlier 131 µV / 82 V/m conversion was
four times too large. Even corrected, this is roughly 205,000 times the
experimental 1 µV/cm transport criterion; the numeric dimensionless threshold
has not been retuned to match experiments.
Screening is an explicit approximation here; a Pearl-length comparison alone
does not verify its quantitative error. The paper does not specify enough
contact/probe/initialization detail to claim an exact numerical reproduction.
