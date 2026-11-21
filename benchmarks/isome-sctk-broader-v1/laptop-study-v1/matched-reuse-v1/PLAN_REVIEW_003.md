# Independent paired material preflight

21 November 2026. **PASS for one prescribed original-first, cached-second material comparison.**
This is prospective execution approval, not a prediction of acceptance or speedup.
Root must recheck available disk space and exclusive operation before launch.

## Verification

The final source-manifest SHA256 is `dac3115ad2dd211c12ce728a0db503f2397564af7c2145d811c8d254271cc97d`.
All ten pins and three Python AST syntax checks passed independently.
Independent command `python3 -B -m unittest discover -v -p 'test_pair.py'` passed eight tests in 0.976 seconds.
They include actual SIGTERM cleanup with a harmless child and failed receipt preservation.
They also cover stale variants, scalar and trajectory mutations, wrong command paths, and wrong saved argument paths.
The saved 4 K gate passed its separate independent review in `QUALIFICATION_REVIEW.md`.
No numerical kernel or nonlinear solver ran during this preflight review.

## Corrected boundaries

The reader now joins `a2f_file` and `outdir` in parser, solver, and post-solve arguments to each recorded command.
Only after those joins does it remove the expected arm-specific paths from numerical comparison.
It checks the cached variant, cache and loader hashes, and exact generated solver body.
Both arms still pass the unchanged physical saved-output reader.

Both copied controllers receive the same four 2400-to-1200 budget substitutions.
Two additional exact substitutions redirect output-limit checks to the shared parent tree.
That tree includes both arms, prepared sources, logs, and generated solver files.
Thus inner polls account for the combined output rather than only the active arm.
The preparation regression verifies these copied-controller changes and updated manifest hashes.

Arms execute in the current Python process and directly own Julia through the qualified helper.
There is no outer Python child whose separate Julia group could survive the earlier nested-group kill path.
Cancellation follows the inner helper's cleanup and failed receipt path.
Original scientific files remain unchanged in their original locations.

## Frozen scope

Run the original arm first and the cached arm second, once each.
Each must independently complete the same nine-point operational bracket with unchanged physical and convergence settings.
Accept only matching scalar output bits, classifications, iteration counts, parsed parameters, and printed iteration rows.
Printed rows are rounded and do not certify a saved full-vector nonlinear trajectory.
Do not retry automatically or discard a failed attempt.

The checked batch budget remains 2,400 seconds, with 1,200 seconds per arm and unchanged 420-second point reservations.
Source preflight, final receipts, and cleanup retain the documented checked-budget limitations.
The combined 64 MiB threshold is polled, not a filesystem quota. Memory remains advisory.
Individual-child high-water RSS is cumulative across these in-process arms; use separately sampled arm RSS for an arm comparison.

Charge cache construction and compilation to the cached arm.
Report preparation, runner, reader, failed qualification, and review costs separately from timed solver work.
Fixed arm order and one paired observation limit the performance conclusion to this host and model.
No optimized result, whole-solver speedup, experimental Tc, or resolved SCTK equivalence is accepted in advance.
Obtain independent saved-output review after completion before making the paired result claim.
