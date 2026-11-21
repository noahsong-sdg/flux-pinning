# Performance target after the reference run

Source audit, 21 November 2026. No optimization claim.

## Trace

The packaging entry calls the unchanged native-conversion worker.
That worker parses the input and calls IsoME.solve_eliashberg.
The solver in TcSearch.jl constructs the temperature-specific frequency grid.
It then repeatedly calls eliashberg_eqn in EliashbergEq.jl.
The constant-DOS scalar branch constructs indexed phonon-coupling vectors inside every iteration.
Its dot products combine those vectors with the changing gap-dependent weights.

The grid and phonon spectrum stay fixed within one solve.
The gap-dependent weights change every iteration.
The Coulomb ramp also changes during the first ten iterations.
Therefore the complete weighted pairing vector is not initially invariant.
A cache that ignores that ramp would change the model's iteration path.

In this pinned code, sparse frequency sampling activates below 2 K.
All temperatures in the current 4–16 K reference use the uniform grid.
Do not describe this particular calculation as an IR-compressed run.

## Candidate improvement

Test exact reuse of the fixed indexed phonon combinations.
Retain the original dot-product order and changing Coulomb ramp.
Charge cache construction time and additional memory.
Keep temperature, grid, spectrum, coupling, and convergence rules fixed.
Do not replace the pinned reference in place.

First test full numerical responses on saved or explicitly generated input vectors.
Include different temperatures, gaps, Coulomb-ramp values, and changed contexts.
Require independent review before a new material solve.
A later optimized variant needs its own source identity and prospective execution contract.

## What the reference can tell us

Report each point's wall time and iteration count.
Report the fraction spent in the slowest point.
That identifies a slow operating condition, not a measured function-level bottleneck.
Use profiling before claiming which internal operation dominates.

The main metric remains total time to the accepted operational bracket.
Record setup, input preparation, verification, failures, and memory separately.
The present reference reuses installed dependencies.
Its runtime is not the cost of a fresh-machine installation.

The stronger SCTK eigenpair-certification workflow remains a separate target.
An optimization of this scalar branch does not establish a speed improvement for SCTK.
