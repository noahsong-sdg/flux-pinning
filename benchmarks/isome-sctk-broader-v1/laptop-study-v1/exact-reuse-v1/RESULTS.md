# Exact scalar kernel reuse

21 November 2026. Private local result.

## Result

All 144 registered comparisons passed.
Each output component has the same Float64 bits as the original function.
The test used three real Nb grids, four gap shapes, four ramp values, and three Coulomb values.
The independent saved-output review passed.
See [the review](RESULT_REVIEW.md) and [measurements](result-001/MEASUREMENTS.toml).

| Temperature (K) | Grid size | Original bytes per call | Cached bytes per call | Warmed kernel ratio |
|---:|---:|---:|---:|---:|
| 10 | 1663 | 158053792 | 108704 | 4.72 |
| 15.53125 | 1071 | 66284320 | 70816 | 5.34 |
| 16 | 1040 | 62502048 | 68768 | 5.41 |

The ratio is original call time divided by cached call time.
Each path used 50 timed calls in five alternating rounds.
The complete test took 11.68 seconds.
Peak individual-child RSS was 1,702,871,040 bytes.
This includes the constructor and ownership tests, not only a map call.

## Mechanism

The original function rebuilds fixed phonon arrays for each iteration.
The candidate builds those arrays once for each temperature and grid.
The gap weights and Coulomb ramp remain dynamic.
The dot products retain the original argument order.
No matrix multiplication or changed reduction replaces them.

The candidate trades retained memory for less repeated allocation.
At 15.53125 K, the retained cache arrays occupy 18,361,224 bytes.
At 10 K, they occupy 44,262,408 bytes.
These quantities are not total process memory.
Cache storage grows with the square of the grid size.
A lower allocation count does not establish lower peak RSS.

## Limits and next test

This is a function test, not a nonlinear transition search.
It does not establish a complete-run speed improvement.
It does not establish a new physical effect or a novel numerical method.
Full-vector hashes are retained; the full vectors are not exported.
The sealed script checks all components during execution.

The next test uses the larger 4 K grid and the integrated solver source.
Then a matched full bracket can measure the total benefit and memory cost.
See [the prospective matched plan](../matched-reuse-v1/PLAN.md).
