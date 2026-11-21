# Exact scalar kernel reuse qualification

Registered before execution on 21 November 2026.
Do not change the reference package or material acceptance criteria.

## Problem and candidate

The constant-DOS, mu-star branch of the pinned Eliashberg function reconstructs
indexed phonon arrays during each iteration. The grid and coupling stay fixed
within a solve. The gap and the Coulomb ramp change.

Cache the original lambda-minus and lambda-plus vectors as matrix columns.
Copy the temperature grid into the cache. Do not retain caller-owned arrays.
Keep both dot arguments, their order, the Coulomb subtraction, and final updates.
Do not use matrix multiplication, fast-math, or a changed summation rule.
Use this implementation only for the uniform, fully evaluated scalar branch.
The upstream code and the resolved SCTK solver remain unchanged.

## Frozen numerical gate

Use the pinned real spectrum, parser, cutoff conversion, and Julia 1.10.10.
Use one Julia thread and one BLAS thread.
Test the actual uniform grids at 10, 15.53125, and 16 K.
Test zero, flat BCS, decreasing positive, and sign-changing gap vectors.
Test Coulomb ramp weights 0, 0.1, 0.5, and 1.
Test mu-star 0, the parsed native value, and 0.4.
This gives 144 full-vector comparisons.

Require finite outputs and identical Float64 bit patterns in every component.
No tolerance increase or component omission is permitted.
Check caller-input mutation, changed contexts, repeated calls, and result aliasing.
The cache must not change after a call.
Small tests must reject a nonuniform grid, a wrong coupling size, and a wrong gap size.
Keep any failed output. Do not retry automatically.

## Measurement

Compile both paths before timing.
Record cache build time, allocated bytes, and retained array bytes separately.
Measure 50 calls per path and context using the same gap and full Coulomb weight.
Alternate path order across five rounds of ten calls to limit order effects.
Save all round times. Record allocations for one warmed call per path.
Record output hashes, maximum component errors, runtime versions, and source hashes.
The unit workload measures the function, not a complete nonlinear solve.
Do not claim a material-run speed improvement from these timings.

## Limits

Use one bounded kernel-only run with 180 seconds of checked command time.
Use the existing reviewed process supervisor and sleep-inclusive clock.
Use a 64 MiB polled output threshold. Memory stays advisory.
No upstream DFT, new material transition search, or SCTK action is authorized by this plan.
Hash this plan and all experiment sources before launch.
Require independent review before any optimized material run.
