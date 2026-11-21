# How this port works

The physical unknowns are the superconducting gap and the electron mass-renormalization
function on a Matsubara frequency grid. The nonlinear iteration changes these unknowns.
It does not change the phonon coupling at a fixed temperature.

The native scalar kernel selects two coupling vectors for each frequency row.
It forms their sum and difference on every iteration.
The cache computes those same vectors once and retains them as contiguous columns.
It still computes the gap-dependent normalization and Coulomb-ramp subtraction on every call.
It uses the same dot-product order and final normalization as the native kernel.
This trades retained memory for less repeated work.
The full-vector qualification checks every component, not only the first gap entry.

The port retains the original v2 solver.
It creates a separately named solver with three checked edits to the pinned source.
This keeps mixing, stopping conditions, initialization, and output in the native body.
The saved-data reader independently reconstructs this body.
A source hash change or an unexpected edit anchor stops the port.
Changing the whole module or replacing the original method would make the comparison harder to audit.

## Preflight timeout correction

The first draft checked a point deadline after reading the next point marker.
Reading that marker reset the timer. A late result could therefore hide a deadline violation.
In simple terms, the clock restarted before the controller checked whether the old point was late.

The controller now checks the existing deadline before it reads a new marker.
It requires a full point reserve before it sends the next admission message.
The Julia process waits for that message before solving the next point.
A harmless worker test creates an expired point and a new marker together.
The test requires rejection and verifies that the next point receives no admission.
This changes the check order and enforces the registered boundary.
Increasing the allowance or adding a grace period would change that boundary.

Review also found that the copied qualification function lacked its old bit/hash helpers.
Those helpers were outside the function in the original file.
The port restores their exact definitions before numerical execution.
No kernel arithmetic or comparison tolerance changed.

## What the stopping test means

The native convergence test measures the relative change between two mixed gap iterates.
It is not an independent full-operator residual certificate.
A small gap has a separate termination message and a NaN return sentinel.
The native solver can also return NaN after a numerical failure or iteration exhaustion.
The runner and reader distinguish these cases using the trace.
They reject failure text, warnings, and exhausted iterations.
They do not convert a failed solve into a hot classification.

The v2 parser and mixing schedule remain native.
The old v1 input processing and trajectory are not used as an acceptance target.
The result can support an exact optimization of this specified v2 workflow.
It cannot establish experimental transition-temperature accuracy.
