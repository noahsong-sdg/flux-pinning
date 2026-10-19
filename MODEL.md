# Modeling choices and source checks — 2026-10-19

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
V0 = 4ξ²Bc2/(μ0σλ²), τ0 = μ0σλ². The package's K0 conversion includes a factor
four convention in its terminal-current conversion; Jdp is therefore computed
from fundamental constants rather than inferred from K0. Tests independently
check both Jdp and I = J × width × thickness.

This is an idealized thin, dirty, near-Tc TDGL model. Choosing ε = 1 does not
establish an actual operating temperature for a real material. Dimensional currents
and voltages are illustrative scalings. Point probes, edge barriers, finite sample
size and initial vortex configuration can all influence the apparent onset.

## Reference comparison

The [MIT paper, v1](https://arxiv.org/html/2510.22424v1) uses the same film aspect
ratio, λ/ξ, d/ξ, field, γ, metallic-inclusion ε values and threshold. Our probe
positions and time windows are explicit choices, not verified matches. We use a
sampled sweep instead of bisection, start with a clean film, and have no trained
surrogate or PPO implementation. The 15× claim compares to a random initial
layout; it does not establish optimizer superiority under equal total budgets.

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

For these illustrative scales, 0.02 V0 is about 131 µV across a nominal 1.6 µm
probe separation (about 82 V/m). This is not a 1 µV/cm transport criterion.
Screening is an explicit approximation here; a Pearl-length comparison alone
does not verify its quantitative error. The paper does not specify enough
contact/probe/initialization detail to claim an exact numerical reproduction.
