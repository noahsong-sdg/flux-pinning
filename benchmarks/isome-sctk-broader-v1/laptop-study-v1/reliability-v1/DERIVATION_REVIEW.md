# Independent zero-gap derivation

Scope: the pinned current IsoME uniform, isotropic, constant-DOS scalar-Coulomb map. This is a prospective diagnostic, not a change to earlier operational bracket criteria. No numerical experiment was performed for this derivation.

## Exact finite-grid map

Use one-based indices i,j=1,...,N, positive Matsubara frequencies w_i=(2i−1)π k_B T, and c=π k_B T. The native coupling array has λ[q+1] for bosonic index q. Define

B⁻_ij = λ[|i−j|+1] − λ[i+j],

B⁺_ij = λ[|i−j|+1] + λ[i+j],

A_ij = B⁺_ij − 2 μ_ME.

The factor two is required by the native positive-frequency reduction. The μ_ME subtraction applies to every retained column; this branch has no separate per-column Coulomb step function. These expressions use the final Coulomb ramp weight one.

From `current-scalar-v1/vendor/IsoME/src/EliashbergEq.jl:268–308`, the native output is

Z_i(Δ) = 1 + (c/w_i) Σ_j B⁻_ij w_j / sqrt(w_j²+Δ_j²),

F_i(Δ) = (c/Z_i(Δ)) Σ_j A_ij Δ_j / sqrt(w_j²+Δ_j²).

At Δ=0,

Z⁰_i = 1 + (c/w_i) Σ_j B⁻_ij,

J_ij = ∂F_i/∂Δ_j = c A_ij / (Z⁰_i w_j).

The derivative of Z is zero at the origin. Also, its contribution multiplying the zero gap numerator vanishes. Do not replace Z⁰ by one or by a finite-gap Z from a prior solve.

For finite positive Z⁰ and w, define diagonal S_i=sqrt(w_i/Z⁰_i). Then

K = S⁻¹ J S,

K_ij = c A_ij / sqrt(Z⁰_i w_i Z⁰_j w_j).

K is real symmetric because A is symmetric. If K y = ρ y, the corresponding gap direction is Δ=S y. This orientation matters: multiplying y by sqrt(Z⁰ w) gives the wrong gap direction.

The continuous pairing bifurcation is conditional on the **largest algebraic eigenvalue** crossing +1. Do not substitute the largest absolute eigenvalue. A large negative repulsive mode may destabilize raw fixed-point iteration without indicating a superconducting transition. The derivative of the numerically mixed iteration also differs from the unmixed physical map above.

## Cutoff and input conventions

`TcSearch.jl:33–35` uses M=ceil((omega_c/(π k_B T)−1)/2), N=M+1, with all frequencies through index M. The largest frequency can exceed the nominal cutoff. Retain this exact rule in both map and Jacobian; do not silently floor or truncate it. N changes discretely with temperature, so finite-cutoff eigenvalues need not form a globally smooth or monotone curve. A bracket search must verify endpoint signs and report its finite-grid scope.

`ReadIn.jl:131–166,904–933` passes the numerical frequency cutoff into the native conversion. In the unmodified scalar branch, absent its conversion cap,

μ_ME = μ / [1 + μ log(E_el/omega_c)].

μ_AD instead uses the parsed phonon support. Use the native parser and record actual converted values. If studying cutoff convergence at fixed bare μ and E_el, recompute μ_ME for each cutoff. Holding μ_ME fixed answers a different question. The native cap can modify the conversion scale while leaving the solver cutoff unchanged; retain or explicitly reject its warning rather than silently ignoring it.

The current v2 parser's 100-point spectrum and mixing floor 0.6 differ from historical v1. This diagnostic does not isolate their effects. Current-v2 spectrum/grid hashes, normalization declarations, input SHA, physical units, mu convention, and parser source must be recorded.

## Required implementation checks

- Check the full scalar branch and uniform grid; sparse interpolation, variable DOS and explicit Coulomb matrices require different derivations.
- Compare J times several independent directions with centered differences of the **original native** map at zero, across decreasing amplitudes. Expect a second-order finite-difference regime before roundoff. Do not validate only against the cached implementation or the same assembled matrix.
- Verify zero-map output, native Z⁰ agreement, positive finite Z⁰, symmetry defect, eigenpair residual, similarity action and eigenvector transformation. Report tolerances prospectively and do not hide failed directions.
- Distinguish finite-difference truncation error, eigenpair residual, temperature-bracket width and finite-cutoff/spectrum convergence. They measure different errors.
- A zero-gap crossing tests continuous local instability of the chosen finite model. It does not exclude first-order branches, prove thermodynamic stability, establish experimental Tc, or validate α²F normalization.
- The older finite-gap threshold bracket can differ from the zero-gap crossing because its 0.01 meV stopping rule and nonlinear iteration tolerance are different estimands. Report both honestly; do not retrospectively relabel old results as invalid or exact Tc.

This derivation is source-based. Execution approval requires review of the concrete prospective plan, code and bounded controls.
