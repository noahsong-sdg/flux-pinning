# Persistent Julia process comparison

Registered on 21 November 2026, before qualification or material execution.

## Question and scope

Can one Julia process reduce the complete cost of the cached scalar Nb bracket?
Compare a fresh nine-process cached arm with a one-process cached arm.
Use the same Mac, installed dependencies, one Julia thread, and one BLAS thread.
Keep the prior model, spectrum, cutoff conversion, and convergence criteria unchanged.
Do not change the qualified cache or nonlinear solver source.
No resolved SCTK, Al, or other material calculation is part of this test.

## State ownership

Load Julia, dependencies, and the cached function once in the candidate process.
Use the unchanged converted_worker for each temperature request.
That worker constructs new arguments, console state, and parsed material arrays.
The unchanged nonlinear function initializes its gap and mixing state locally.
Its cache is local to one solve. Do not carry a gap or cache to the next temperature.
Collect unreachable Julia objects after each request and include that cost in timing.
Keep the input spectrum path fixed to the pinned package file.

Before material execution, run a kernel-free reset fixture in the actual server.
Send temperatures 10, 16, and 10 K, in that order.
The fixture solver records its fresh input state, then deliberately changes it.
Change arguments, a material array, and console state.
Require all three initial snapshots to match the frozen input parameters.
Require the repeated 10 K snapshots to match, one PID for all requests,
correct request/completion identity, and fresh output directories.
Record fixture outputs as fixture data. Never pass them to the physics reader.
Use at most 180 seconds and the same 64 MiB output threshold.
The kernel-free fixture has a 30-second point limit, including startup for its first point.

## Process and resource controls

The Python controller directly owns each Julia process group.
Do not add a nested child Python controller.
Keep the sleep-inclusive clock and reviewed unreaped-leader cleanup.
The persistent process uses framed, base64-encoded TOML requests on stdin.
Each request has its own sequence, temperature, and destination.
Accept a point only after an atomic completion file matches the request and worker PID.
An early exit, malformed or stale marker, timeout, or solver error fails the arm.
Preserve partial outputs and the failed receipt. Do not retry automatically.

Keep 420 seconds per point, including startup for the first point.
Allow 1,200 checked seconds per arm and 2,400 seconds for the combined batch.
Reserve a full point allowance before each request.
Use the common output root for the polled 64 MiB limit.
Memory remains advisory. Missing memory samples are not zero usage.
Record per-arm sampled descendant RSS and cumulative child high-water RSS separately.
Require at least 1 GiB of available disk before dispatch.
Test cancellation, timeout, wrong markers, and shared output limits without physics.

## Frozen material comparison

Run the isolated cached arm first, then the persistent cached arm.
Both use the same prepared package and spectrum.
Use the unchanged nine-point bisection between 4 and 16 K.
Each arm must reproduce 15.53125–15.625 K, with width 0.09375 K.
Keep minGap 0.01 meV, conv_thr 1e-5, and 100,000 solver iterations.
The parser first receives 5,000 iterations; the existing adapter changes only that allowance.
Keep native solver termination semantics. Warnings or exhausted solves are failures.

Independently reconstruct both bisections from saved data.
Compare all returned scalar bits, classifications, iteration counts, and printed iteration rows.
Require the documented hot-gap sentinel on both paths.
Bind actual parser paths, runtime source identities, requests, and completion records.
The rounded printed rows are not a saved full-vector nonlinear trajectory.
The earlier 192 full-vector kernel cases remain separate evidence.

## Cost and interpretation

Time each complete arm, preparation, and independent verification.
Include startup, compilation, parsing, cache construction, collection, failures, and request handling.
Exclude dependency installation from both timed arms and report that exclusion.
Report worker startup time as a separate component of the candidate arm.
Do not compare the new candidate only against the older saved baseline.

This is one fixed-order paired observation on one host.
It cannot establish a general speedup across laptops or performance variance.
It does not establish experimental Tc accuracy or a new physical mechanism.
Obtain independent preflight and saved-output review before making a performance claim.
