# Independent V3Si cutoff follow-up preflight

**PASS for one separately registered, root-supervised ≤180 s follow-up.** No Julia or material solve was executed by this reviewer. Saved-result acceptance requires a later independent review.

Verified SOURCES.json SHA `12cb3c1409029cf6ad3af379586d0133842530711b39557dce72d3661ecaa820` and all 63 actual pins. Ran `python3 -m unittest -v test_followup.py`: five tests passed in 0.002 s. Three Python AST checks passed.

Traced guarded inclusion of the unchanged panel math, raw inputs, interpolation, Coulomb conversion, symmetric stability matrix, eigensolver, frequency cap, runtime checks, and owned-process cleanup. The new `main(output)` contains loop counters and per-case variables; the prior global soft-scope counter defect is absent. Original SETTINGS and panel results are not rebound or edited.

Exactly 24 roots are registered: four μ_AD settings, grids 200/400, and cutoff factors 20/40/80. The reader independently reconstructs physical context, bisection trajectories, saved point joins, frequency counts, residual and monotonicity gates. The final reference uses all four 40/80 intervals, both cutoff gaps, both grid gaps, and the registered union width. The two 20-factor intervals remain diagnostic. Failed or unattempted cases remain unresolved; PROCESS acceptance alone does not mean numerical reference qualification.

The runner verifies the original physical-grid qualification and all pins before execution, subtracts actual preflight time from the 180 s allowance, and rehashes afterward. It uses the qualified direct-group supervisor, sleep-inclusive observer, 64 MiB polled output threshold, 1 GiB disk floor, exclusive output, advisory memory, and one Julia/BLAS thread. Root must also supervise the complete 180 s externally: inherited `at_temperature` has the original longer internal check, and a single LAPACK call cannot be interrupted by Julia's between-point polls. Retain any timeout and partial files; no automatic retry.

The source preserves the original AD brackets and all numerical gates. No new eigenvalue map or low-frequency spectrum model is introduced. The demonstrated old failure is cutoff-control disagreement, not proof that discretization alone explains it. Original 10/20 unresolved labels must remain unchanged even if this follow-up passes.

The primary versus legacy-left moment differences describe moment sensitivity only. They do not establish a legacy native AD or Tc shift: native `calc_AD_Tc` drops frequencies ≤0.01, while the descriptive legacy moments include the first 0.01 row. Primary support has raw minimum >0.01, so that mismatch does not affect the registered primary calculations. Input-tail and experimental accuracy remain unqualified.
