# Scalar gap-map profile

Date: 21 November 2026. Private local result.

## Measured result

The bounded profile completed in 7.71 seconds.
The [independent review](RESULT_REVIEW.md) passed for this fixed-input scope.
It used the pinned real Nb input at 15.53125 K.
The grid has 1,071 uniform Matsubara frequencies.
Julia and BLAS each used one thread.

One call allocated 66,284,320 bytes, or 63.21 MiB.
Fifty calls took 0.19218 seconds after compilation.
The mean was about 3.84 milliseconds per call.
Peak individual-child RSS for the complete process was 1,053,835,264 bytes.
Allocation per call is not resident memory.
The runtime can reuse memory after it becomes unused.

The sampling profile contains 456 snapshots.
No buffer-full warning appeared. Raw buffer occupancy was not retained.
It shows repeated array indexing, broadcasts, and temporary array construction.
Inclusive sample counts overlap. Do not add them as independent costs.
See [the profile](result-001/PROFILE.txt) and [the measurements](result-001/MEASUREMENTS.toml).

## Interpretation

The pinned function reconstructs energy-indexed phonon arrays for each iteration.
Some terms depend only on fixed frequencies and interaction inputs.
Exact reuse is a concrete optimization candidate.
The Coulomb ramp changes during the first iterations and must remain dynamic.
The original summation order must also remain unchanged during the first equivalence test.

The profile uses the flat initial gap and full Coulomb ramp weight.
It does not represent every state of the nonlinear solve.
It does not establish a speed improvement for the full transition bracket.
It does not establish novelty relative to other solver versions.

## Next gate

Implement the smallest exact-reuse candidate in a separate comparison path.
Compare both functions at initial and nonuniform gap states.
Test the early Coulomb ramp values as well as full weight.
Use the existing numerical acceptance criteria.
Measure compilation, initialization, total solve time, and peak memory separately.
Only a matched complete-run test can support an end-to-end speed claim.

The plan and script were hashed before execution.
The execution receipt is [RESULT.json](result-001/RESULT.json).
Keep its recorded pending-review status as launch-time evidence.
A separate review records the later audit decision.
