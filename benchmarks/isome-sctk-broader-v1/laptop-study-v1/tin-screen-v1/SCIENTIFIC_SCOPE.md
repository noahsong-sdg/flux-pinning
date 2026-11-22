# TiN screen: scientific scope and matched baseline

**Verdict:** a useful, narrow computational verification task; not yet a TiN-film selection tool or a new superconductivity method. Keep the already chosen **4.2 K and 10 K** screens and their registered boundary/uncertainty rules. Do not move them after observing TiN results. No solver, test, or material execution was performed for this review.

## What the input establishes

The author-released `TiN-prim-a2f-phdos.dat`, commit `5b6bd747f80016da5ccd51db73c110a8ecc6abf6`, SHA256 `291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd`, is a real calculated spectrum with explicit THz/α²F/phonon-DOS columns. The [source paper](https://arxiv.org/html/2501.13791v3), Fig. 2(e), identifies TiN DFPT spectra; Appendix VII.4 describes bulk harmonic DFPT/EPW generation. Its normalization definition is λ = 2∫α²F(Ω)/Ω dΩ. See the separate `nbn-followup-v1/TIN_INPUT_SEMANTICS.md` for exact acquisition evidence.

This supplies a bulk phonon-mediated interaction projection. It does not supply film-specific stoichiometry, thickness dependence, disorder, interface effects, Coulomb interaction, or a measured transition. A constant-DOS isotropic ME calculation adds those approximations and an assumed μ*. The paper's device model also uses other inputs—quasiparticle DOS, gap, diffusion/resistivity and geometry—and is not reproduced by this Tc screen. Its approximate parameter table has already been viewed; it must not become a fitting target. TiN is new to this ME evaluation and a new producer relative to the earlier panel, not a blinded unknown-label experiment.

**Honest decision:** “For this released spectrum and fixed scalar interaction convention, does the numerical model place Tc above the fixed screen, and can AD safely avoid an ME calculation?” This is computational triage. Even a robust above-4.2-K result would not demonstrate a usable device at 4.2 K: no current, field or operating-margin requirement is represented. Treat μ* sensitivities as separate conditional decisions, not calibrated uncertainty probabilities.

## Exact official nonlinear comparison is possible

Use the current frozen official IsoME **2.0.0**, commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`, as a **version-specific** comparator, without claiming it is the latest release. This identity is recorded by `current-scalar-v1/UPSTREAM_FILES.json` and its README; `env/Manifest.toml` resolves IsoME 2.0.0 to `../vendor/IsoME`. The historical `21bf3e…` commit is not the comparator for this study. Read path in this actual vendor tree: `ReadIn.jl` → `TcSearch.jl:solve_eliashberg` → the cDOS/μ* overload of `EliashbergEq.jl` (lines 268–310). The existing `public-panel-audit-v1/panel.jl` computes its zero-gap linearization.

Read-only SHA256 checks matched the frozen `current-scalar-v1/SOURCES.json` entries:

| Current local file | SHA256 |
| --- | --- |
| `vendor/IsoME/src/EliashbergEq.jl` | `d0c7c7ff94b2e946f6e141d8273b5b7a714d99dcd81430c37604439d21a80f5a` |
| `vendor/IsoME/src/TcSearch.jl` | `0289c2a8ae392455eb7e3a759773acc3e7bc79fc72be98954b3601dfc4e371d7` |
| `vendor/IsoME/src/ReadIn.jl` | `9690944047007384a708d477b5dd53217a8715661e6f799f92719e5aeddef74f` |
| `env/Manifest.toml` | `770b402505abdb982315f54b30e1acf4cf13c7f3604c4a089dc81de3fc45e459` |

The fixed nonlinear map uses positive Matsubara frequencies, λ− in Z and λ+−2μ* in the gap update. At zero gap, its derivative is similar to the panel's symmetric matrix `π kBT (λ+−2μ*) / sqrt(Z_i ω_i Z_j ω_j)`. Thus an eigenvalue crossing at 1 tests the normal-state linear instability of the **same finite-grid equations**. Nonlinear fixed-point convergence is a different numerical process; agreement must be checked rather than assumed.

To preserve physics in an implementable comparison:

1. Supply both methods the **identical saved energy/α²F arrays**, unit constants, quadrature and preprocessing. Raw-file equality alone is insufficient: current official `readIn_a2f` resamples from 0.01 meV with the raw input's point count, uses zero extrapolation and clips negatives; the panel has a different explicit interpolation path. Parse once into a disclosed common input, verify vector hashes, and pass those arrays to the unmodified official numerical routines. This is a controlled official-routine comparison, not an untouched default-CLI benchmark.
2. Set `cDOS_flag=1`, `include_Weep=0`, full Matsubara sampling, Coulomb weight 1, the same nominal ωc and explicit μ*_ME. Preserve the registered unfitted μ*_AD values and conversion `μ*_ME = μ*_AD/[1−μ*_AD ln(ωc/Ωref)]`, with the **same declared Ωref**. Pass **both μ*_AD and μ*_ME** if using `InputParser!`; otherwise it chooses Ω where α²F>0.01 and can apply fallback clamps. Do not invoke those defaults or silently fit a replacement μ*.
3. Match `M=ceil((ωc/(π kBT)−1)/2)` and frequencies `(2n+1)πkBT`, n=0…M. The last retained frequency can exceed nominal ωc. Both examined maps subtract Coulomb repulsion over **all retained columns**; neither has an extra independent θ cutoff. Adding one changes the finite model. Match this rule first, then report shared cutoff convergence; Morel–Anderson conversion is a modeling convention, not proof that finite-cutoff errors cancel.
4. Use `solve_eliashberg` with the original update/mixing and recorded initialization for the nonlinear arm. Its cDOS return is only `[Z₀, Δ₀]` (`TcSearch.jl:199,241,354`), not the final Matsubara vectors. Finite native scalar outputs plus the retained convergence/termination trace support an **operational classification** under the registered rules; they do not establish an independently recomputed full-vector residual or certify the bifurcation. Such a residual claim would require separately retained final vectors and an independent map evaluation, neither supplied by this return API. Do not reuse the Nb benchmark's bare μ=0.3 / 9,000-meV settings: those are a different physical specification. A zero gap or `minGap` termination alone is not a proof of Tc: zero is always a fixed point. Failed or slowly converging near-critical runs remain unresolved.

## Usefulness and stop rules

Retain three baselines: full AD, direct linearized ME, and the official nonlinear method under matched inputs. Measure the **same fixed-screen workload**, including setup and JIT; a full nonlinear Tc search versus a single threshold eigenproblem is not a causal speedup comparison. Spectral/grid/cutoff checks must resolve each decision to the existing tolerance; do not hide failures by narrowing the test set.

This study can falsify a material whitelist, a parser assumption, a finite-grid derivative error, or an alleged practical gain. It cannot establish algorithmic novelty: AD and linearized ME are established tools. If AD already makes both decisions correctly, expensive ME adds no demonstrated decision value here. If linearized ME wins, the contribution is a reliable bounded implementation/useful workflow, not new physics. If disagreement disappears under matching preprocessing/cutoffs, report a convention bug rather than a physical result. If decisions change across reasonable fixed μ* values, retain model dependence and do not announce a film recommendation. One additional TiN input is a meaningful out-of-development check, not population-level validation.
