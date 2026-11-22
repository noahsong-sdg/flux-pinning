# Public scalar input audit — 2026-11-21

**Four complete public spectra acquired; suitable for a specified scalar-model panel, not four unseen materials or an experimental-accuracy test. No solver was run.** All four fresh downloads match the SHA256 of the earlier retained public release. Only 58,180 bytes of spectral payload were downloaded; HTTP headers are retained separately. Existing studies were not modified.

## Selected panel

| Input | Release identity | Why retain it | Historical processed λ / maximum energy |
|---|---|---|---|
| Al | `nso/Al1-150692` | Weak-coupling elemental case; low Tc stresses the low-temperature numerical domain | 0.4212 / 39.6403 meV |
| SOC-Pb | `so/Pb1_Fm-3m_105588` | Soft heavy-element spectrum with SOC; preprocessing edge case | 1.4616 / 7.85881 meV |
| Nb | `nso/Nb1-151406` | Existing transition-metal anchor; development/regression case | 1.3111 / 26.3058 meV |
| V3Si | `nso/Si2V6-186003` | A15 compound and much stronger coupling in this released scalar projection | 3.5927 / 43.6311 meV |

The last column is **previously saved parser output**, not newly computed physical truth: `/Users/noahs/omega/isome-panel-native-v1/spectra-v1/INPUTS.json`. Those values depend on its documented linear interpolation, 0.01 meV lower grid limit, and negative clipping. They motivate diversity, not agreement with measured material properties. The common release/producer also limits independence.

Primary provenance: the [author's data page](https://mkawamura.ynu.ac.jp/data/) links the [public release](https://arim.mdx.jp/nextcloud/s/zqS4RXS8zaD26p5) to [Kawamura et al., arXiv:2603.05123](https://arxiv.org/abs/2603.05123). The source paper concerns SCDFT; using its scalar spectrum in isotropic constant-DOS ME does **not** reproduce its full calculation. Exact per-file URLs, hashes and byte sizes are in `MANIFEST.json`.

## Units, columns and normalization contract

Every downloaded file explicitly heads its first columns `Frequency[Ry], a2F, DOS[Ry]`; subsequent columns are partial DOS. Use **column 1 for positive phonon energy in Ry and column 2 only for scalar α²F**. Do not treat DOS or PDOS columns as extra smearings. Each contains exactly 100 ordered positive-energy rows; all selected α²F values are nonnegative except the single Pb row described below.

The scalar convention is dimensionless α²F with `λ = 2 ∫ α²F(Ω)/Ω dΩ`. Convert the energy axis only: the pinned legacy IsoME parser uses **1 Ry = 13605.662285137 meV** and leaves column 2 unchanged. No unit-area normalization, target-λ scaling, extra DOS factor, or factor of two for spin is authorized. A different energy conversion constant must be disclosed and applied consistently; it is not an amplitude correction. The raw header alone does not document every upstream spin/Brillouin-zone convention; this is the released scalar α²F consumed in the standard isotropic convention, not an independently rederived microscopic normalization.

Direct code evidence: pinned `IsoME.jl` commit `21bf3e225bae36d993979e95f0a6ebdb95c0f53a`, [ReadIn.jl](https://github.com/cheil/IsoME.jl/blob/21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/ReadIn.jl), lines 285–304, converts `omega_raw` only. [AllenDynes.jl](https://github.com/cheil/IsoME.jl/blob/21bf3e225bae36d993979e95f0a6ebdb95c0f53a/src/AllenDynes.jl) defines the spectral moments. These code conventions and the saved conversion audit agree; no experimental renormalization was used.

**Pb preprocessing must be frozen before predictions.** Raw line 27 has Ω = 0.000150179430016231 Ry and α²F = −0.0000714825140099159. Preserve raw bytes. Recommended primary scalar input: explicitly clip negative ordinates to zero, piecewise-linear interpolation, zero below the first sample and above the final sample; use the identical processed spectrum for every method. Report the difference in λ and moments from clipping and from the legacy left extrapolation as a preprocessing sensitivity before claiming numerical agreement. This recommendation is prospective; no transformed files or sensitivity results were generated here. If that change matters to the declared tolerance, retain preprocessing uncertainty rather than tuning it to match an answer.

## Heldout status and exclusions

All four materials were previously examined in the scalar panel. Nb is an anchor; Al/Pb/V3Si can be locked **evaluation cases for a new implementation**, but none is a genuinely unseen scientific holdout. Do not select thresholds, solver settings or μ* after seeing their new outcomes. A four-material panel cannot establish population-level generality, and random splits of frequency bins are not independent material holdouts.

Two alternatives were investigated but not promoted:

- The author release's H3S 200 GPa directory was already recorded as lacking the shared `pwscf.a2F.dat` in its root. No large interactions were acquired or reconstructed to manufacture a spectrum.
- [Simon et al.'s public NbN data](https://github.com/qnngroup/proj-KE-solver/tree/5b6bd747f80016da5ccd51db73c110a8ecc6abf6), associated with [PRB 112, 174512](https://doi.org/10.1103/3m2k-mzr6), is an attractive independent-producer reserve. The existing raw `nbn-a2f-ph.dat` has no header, while the pinned `solver.m` reads the different name `nbn-a2f-ph_2.dat` and expects a named THz column. The code converts THz to eV and leaves α²F unchanged, but that filename/header mismatch prevents asserting the archived payload's exact parser contract without further primary-source reconciliation. Do not silently relabel it meV or call its normalization verified. No new NbN download was needed.

## Concrete decision study and baselines

The useful bounded claim is **whether a cheap scalar screen makes the same escalation decisions as a numerically converged scalar model**. It is not whether a material should be synthesized or deployed. Spectra alone omit anisotropy, disorder, DOS variation and manufacturing constraints.

1. Use full Allen–Dynes (including strong-coupling/shape factors) as the cheap decision baseline. Also compare performance against an independently implemented **linearized isotropic ME Tc search**, with its normal-state Z and Coulomb cutoff matched to the target model. A faster nonlinear fixed-point implementation is not useful evidence for a Tc-only task if direct linearized ME already wins.
2. Freeze an unfitted phonon-scale `μ*_AD = 0.10` primary value and `0.08, 0.13, 0.15` sensitivity values. For ME, declare a fixed electronic/Matsubara cutoff such as `ωc = 10 Ωmax` and perform the documented Morel–Anderson scale conversion consistently: `μ*_ME = μ*_AD / [1 − μ*_AD ln(ωc/Ωmax)]`. Check the denominator. Do not simply pass the same numeric μ* to inequivalent cutoff conventions; do not tune μ* to measured Tc. Treat the reference scale Ωmax explicitly rather than silently adopting IsoME's amplitude-threshold-defined support.
3. Primary model decision: escalate a spectrum if its converged scalar Tc exceeds **4.2 K**. Freeze a secondary **10 K** screen and ±0.25 K indifference bands before new outputs. These are explicit computational triage thresholds, not a validated purchasing or laboratory utility function. Report false exclusions, unnecessary escalations and unresolved/boundary cases for each fixed μ*, not only ranking correlation. Do not use experimental Tc as the reference label.
4. Use **converged linearized ME** as the reference label for that stated model, with independent cutoff/grid checks and an uncertainty bracket narrower than the indifference band. Never count iteration failure or domain censoring as a negative screen. Al may require temperatures below the old 2 K domain: the old censor remains untouched; new support must be independently qualified.
5. Report setup-inclusive time, peak memory, amortization break-even, and every failure. The practical baseline set is AD alone, linearized ME alone, and a frozen AD→ME escalation policy. Only claim useful acceleration if it preserves the reference decisions and improves total work against these baselines. If the AD decisions already agree, report that the heavier method added no decision value on this panel.

## Evidence checked and limits

Fresh HTTP downloads succeeded for all four exact URLs. SHA256 matches all four earlier retained files. Header/column scan found 100 increasing-energy rows in each, no missing row blocks, and exactly one negative α²F ordinate in Pb. No spectrum was synthesized, rescaled, digitized from a figure or solved. Numerical precision, source-DFPT convergence, experimental accuracy and unseen-input generality remain distinct unestablished claims.
