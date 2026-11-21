# Current IsoME scalar cache qualification

Registered before execution on 21 November 2026.

## Question and root cause

Can exact reuse of fixed phonon coupling vectors reduce the cost of a current-version
scalar transition search without changing its outputs?
The current scalar kernel rebuilds sum/difference vectors on each nonlinear iteration.
Their grid and phonon coefficients stay fixed within one temperature solve.
The gap normalization and Coulomb ramp do change; keep them inside each call.
Use the previously qualified cache without changing its arithmetic.

## Sources and model

Pin IsoME 2.0.0 commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
Retain its complete source module and MIT license.
Keep old experiment files unchanged.
Use the same unscaled public Nb input (SHA256
`c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3`).
Set bare mu 0.3, electronic scale 10000 meV, and cutoff 9000 meV.
Let the native parser convert the Coulomb couplings.
Use constant DOS, scalar Coulomb, no self-energy export, no analytic continuation,
and no spectrum rescaling. Use one Julia and one BLAS thread, Julia 1.10.10.
Set convergence threshold 1e-5, minimum gap 0.01 meV, iteration cap 100000,
minimum iterations 15, Coulomb ramp length 10, and sparse threshold 2 K.
Require actual uniform sampling at all tested temperatures.
Use the native NaN mixing default: floor 0.6, not the v1 floor 0.5.

The native v2 parser resamples this input onto 100 points, not the v1 1000 points.
Do not replace this preprocessing or require the old transition bracket.
Record parsed grids, coupling, initial gap, and pseudopotentials before solving.
This is a new v2 comparison. It is not an amendment to the v1 evidence.
The new environment retains the installed transitive dependency pins.
Only the local IsoME manifest path, version, and dependency list change.
Keep unused dependency entries; do not resolve newer versions during a measurement.

## Qualification gate

First run only parser and kernel checks, with no nonlinear temperature solve.
Check explicit input settings, native source identity, and the finite parsed quantities.
Require three fresh parser requests (10,16,10 K labels) to start with identical material
and argument state after deliberate mutation of the previous request's spectrum and mu.
Require current-v2 full-vector bitwise equality at 10,15.53125,16 K;
four gap shapes, four Coulomb weights, and three mu-star values: 144 cases.
Retain vector hashes and maximum errors. Require every output component to be finite.
Check repeated calls, no cache mutation, caller ownership, and rejected size/grid errors.
The separately named cached nonlinear solver must differ by exactly three edits:
function name, cache construction after native coupling construction, scalar kernel call.
Do not replace or monkey-patch upstream's original solver.
Require independent source and saved-result review before a material run.

## Matched material gate

Only after qualification passes, run original then cached in separate Julia processes.
Each process performs a nine-point external bisection with fresh physical inputs at every
point: first 4 K, then 16 K, then seven midpoints selected by the saved classifications.
Require the endpoints to be cold and hot respectively.
Use native convergence or the explicit minimum-gap termination only.
Reject warnings, NaN-state failure, or iteration exhaustion; these are not hot scores.
Freeze parsed parameters and material hashes to the qualification result.
Require the same temperatures, classifications, scalar Float64 bits, iteration counts,
and printed iteration rows in both arms. Require final bracket width 0.09375 K.
Do not claim full nonlinear-vector identity from scalar and printed-row equality.
Charge interpreter loading, cache construction, parsing, solves, output, and collection
to each arm. Use compiled modules disabled in both arms; no dependency install is timed.
The fixed order and one host limit general performance claims.

## Bounds

Qualification: at most 180 seconds. Material pair: at most 2400 seconds total,
1200 seconds per arm, and 420 seconds per point including first-point startup.
Reserve a full arm and point allowance before launch.
Use the existing sleep-inclusive clock, owned-process cleanup, and advisory memory observer.
Use a 64 MiB polled output threshold with receipt reserve and at least 1 GiB free disk.
Keep memory policy advisory. Keep partial and failed outputs. No automatic retry.
No DFT, SCTK, Al continuation, new materials, or public publication in this experiment.
