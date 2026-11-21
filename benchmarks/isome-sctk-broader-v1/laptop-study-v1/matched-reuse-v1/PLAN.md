# Matched scalar Nb cost comparison

Registered before material execution on 21 November 2026.
Run only after independent exact-reuse qualification and implementation reviews pass.

## Question

Does exact reuse reduce the complete cost of the specified operational Nb bracket?
Use the same Mac, installed depot, single-thread runtime, and model for both paths.
Preserve the original reference directory and all earlier results.

## Implementations

Prepare two isolated package copies from the pinned reference.
Do not copy earlier outputs or historical fixtures.
Both copies tighten only the Python controller budget from 2,400 to 1,200 seconds.
Bind each copied controller's polled output root to the combined study directory.
Only these time and output-control changes apply to the controllers.
Update each copied manifest for these explicit control changes.
The original worker, physics sources, and independent reader remain byte-identical.
The cached path adds the qualified cache and a source transformation loader.
The loader extracts the original 313-line nonlinear function from the pinned source.
It changes only the function name, cache initialization, and scalar gap-map call.
It rejects models and sparse grids outside the qualified scope.
No stopping rule, mixing update, initialization, or grid resolution may change.
Retain the generated function and its hash for inspection.
Record added variant source identities in each runtime receipt and input manifest.

## Physics and acceptance

Keep all reference physical inputs and numerical tolerances unchanged.
Each arm independently runs the nine-point 4–16 K bisection.
Each temperature starts independently. Do not reuse a prior temperature state.
The expected operational bracket remains 15.53125–15.625 K.
Keep the original seven-minute point limit and 100,000-iteration limit.
An error, warning, exhausted solve, or changed classification fails the comparison.

Run the unmodified independent reader on each package and saved result.
Require the same temperature sequence, classifications, iteration counts,
bit patterns of returned scalar Z and finite gap, and all printed iteration rows.
For hot termination, require the documented NaN sentinel on both paths.
Compare parsed arguments after excluding the package-specific output path.
The printed iteration rows are rounded. They are not a saved full-vector trajectory.
The earlier kernel test provides full-vector bitwise checks on its declared cases.

## Cost and bounds

Use one supervised batch, with at most 2,400 seconds of checked command time.
Allow at most 1,200 checked seconds per arm, within the combined limit.
The original point limits remain unchanged; outer deadlines can stop an incomplete arm.
Use the qualified owned-process helper and sleep-inclusive clock.
Preserve partial output on cancellation or failure. Do not retry automatically.
Use a combined 64 MiB polled output threshold. Memory remains advisory.
Check that at least 1 GiB of disk space is available before launch.

Run the original arm first, then the cached arm. Fix this order before launch.
Both use separate processes for every temperature, as in the accepted reference.
Warm installed dependencies are shared. Installation and downloads are excluded.
Report this order as a limitation, rather than assuming equivalent thermal conditions.
Record preparation time, each complete runner time, reader time, and total time.
Record sampled descendant RSS, individual-child high-water RSS, and output bytes.
Charge cache creation and compilation to the cached runner.
A failed attempt remains part of the study cost.

This is one paired observation, not a distribution of performance across computers.
It can support a conditional cost result for this host and model.
The controller runs each arm in this process and directly owns its Julia groups.
It does not nest a killable Python controller around independently grouped Julia jobs.
Individual-child high-water RSS is cumulative across arms.
Use each arm's separately sampled descendant RSS for the per-arm comparison.
It cannot establish a general laptop speedup, experimental Tc accuracy,
resolved SCTK equivalence, or a new physical effect.

## Integration qualification before material launch

The 4 K grid is larger than the first three qualified grids.
Before a material run, compare all output bits on this full grid.
Use the same four gap shapes, four ramp weights, and three mu-star values.
Require 48 additional complete-vector matches and finite outputs.
Record the grid size, cache bytes, source transformation, and peak process RSS.
This is a kernel test, not a nonlinear 4 K solve.
Run it in a separate 180-second bounded batch under the same output and memory policy.
Obtain an independent saved-output and integration-source review before material launch.


## Reviewed retry changes

The first integration qualification failed before a kernel call.
Julia rejected SHA as a new dependency loaded inside the IsoME package namespace.
Use SHA from the existing entry point's Main namespace instead.
Do not change the package dependency manifest.
Retain qualification-001 and its source copies as failed evidence.
The numerical gate remains 48 full-grid comparisons with identical bits.

Review also found an orphan risk from nested controller process groups.
Use the in-process controller path and test actual cancellation without physics.
This removes the second process ownership layer.
No numerical or convergence rule changes with this control correction.
