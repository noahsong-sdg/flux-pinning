# Independent reliability preflight

Initial decision: **HOLD for executable qualification pending source sealing and supervisor control tests.** Static qualification mathematics agrees with the source-based derivation. Material execution requires a separate saved qualification gate.

I traced `study.jl` against the pinned scalar native map. Its normal Z, gap Jacobian, symmetric similarity transform, largest-algebraic eigenvalue selection and normalized eigenpair residual match `DERIVATION_REVIEW.md`. The centered differences call the original native kernel, not the cached kernel. The 16 cases span both sizes, temperatures, Coulomb values and signed directions. Decreasing perturbation scales check the expected derivative limit. The indefinite diagonal fixture checks algebraic versus magnitude eigenvalue selection. No nonlinear solver is called.

The prospective controls preserve fixed bare mu with cutoff-dependent conversion. The native Allen-Dynes function returns its corrected estimate in element two, in meV; dividing by k_B is the correct temperature conversion. Resampling the already-processed spectrum is explicitly an interpolant quadrature test, not additional physical information. The nominal cutoff retains native ceil-based grid construction.

Before qualification launch, seal and verify the source manifest and pass harmless supervisor failure/cancellation tests. Verify retained failed receipts and owned process absence. No Julia qualification or material solve was run by this reviewer.

## Material issues requiring correction before its separate gate

1. `COMPLETE.toml` currently accepts seven completed cases without computing the registered overlap or numerical-resolution checks. Record execution completion separately from baseline agreement and numerical qualification. Mark numerical qualification incomplete when the highest-level midpoint change exceeds 0.09375 K. A discrepancy must not be rewritten as a physical pass.

2. Search samples remain in memory until a whole case completes. Timeout or an unresolved later eigenvalue can lose earlier sample evidence. Save each completed point incrementally, retaining its identity, value, residual and timing. Preserve failed and partial cases.

3. Material admission currently checks only prior accepted flags and source equality. Verify the qualification phase, zero return code, exact command/source/runtime binding and all 16 derivative-case gates before admitting material work. An accepted Boolean alone is insufficient evidence.

The finite-grid crossing remains conditional on continuous local instability. It does not establish thermodynamic or experimental Tc, spectral normalization, or universal monotonicity. Lower-cutoff agreement is not infinite-cutoff convergence. A changed bracket versus the earlier finite-gap threshold is a distinct-estimand comparison, not permission to alter the old acceptance criteria.

This initial note binds PLAN SHA256 `9613c13577fc0e0d1bea85c47b25ba474d7e672506064f25650a67c043b584bc`. Sources were still being completed at review; final approval must bind the sealed revised manifest and actual control-test results.

## Sealed qualification gate

Decision: **GO for one 180-second parser/kernel-derivative qualification only.** No material execution is approved yet.

The six-file manifest SHA256 is `11e4fb33320a4e6accc1daaa1268847baeeccd82c83d522c96aaa7c01761fabc`. All six entries match current bytes. `run.py`, `read_results.py` and `test_controls.py` passed Python AST parsing. Independently, `python3 -B -m unittest -v test_controls` passed all five tests in 0.755 seconds. They cover actual SIGTERM cleanup with absent worker PID, failed worker, zero exit without evidence, stale pre-migration qualification refusal, and missing derivative cases.

The revised reader checks runtime/source identity and all 16 derivative gates. Material admission now also requires the qualification phase, zero exit, matching source map and accepted saved evidence. Completed material points are written immediately, including a near-unity unresolved result before classification refusal. The material reader reconstructs case settings, saved point joins, bisection and sampled monotonicity. It reports numerical-control status and nonlinear-bracket overlap separately from completed-record acceptance. These address the initial material findings in the source path; their actual numerical outcomes still require later review.

Qualification uses unchanged native scalar calls and the sealed derivative equations. Scope remains finite-dimensional derivative consistency, not material accuracy. The 64 MiB output threshold and 1 GiB free reserve are polled, and memory remains advisory. No Julia execution was performed by this reviewer. Review actual saved qualification records before deciding the separate material gate.
