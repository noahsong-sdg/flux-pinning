# Matched Nb calculation result

21 November 2026. Private local result.

## Main result

Both implementations reproduced the operational bracket 15.53125–15.625 K.
The bracket width remains 0.09375 K.
The cached implementation reduced complete runner time from 272.15 to 104.36 seconds.
The ratio is 2.608 for this paired observation.
The saved time is 167.79 seconds.

| Measurement | Original | Cached |
|---|---:|---:|
| Complete runner time (s) | 272.1495 | 104.3583 |
| Child CPU time (s) | 284.1905 | 108.2762 |
| Peak sampled descendant RSS (GiB) | 1.150 | 1.563 |
| Valid memory samples | 993 | 381 |
| Memory sample errors | 0 | 0 |
| Output bytes before arm receipt | 5799178 | 5910463 |

The cache reduced time but increased measured peak memory.
Do not present allocation savings as a reduction in peak memory.

The host has an Apple M5 processor and 32 GiB of physical memory.
Each calculation used one Julia thread and one BLAS thread.
The runtime was Julia 1.10.10 with the pinned IsoME source.
Other user applications remained open.
Hardware and power observations are in [HOST.json](HOST.json).

## Complete cost

Package preparation took 0.015 seconds.
The independent paired reader took 0.110 seconds.
The combined study took 376.673 seconds, including both arms and final checks.
Each arm time includes interpreter startup, compilation, input parsing, and all nine solves.
The cached arm includes cache construction.
Dependency installation and downloads were excluded from both arms.
Both paths used the same existing installed depot.

The original path ran first. The cached path ran second.
This fixed order and a single pair limit the performance inference.
The test does not measure performance variance or a speed distribution across laptops.

Earlier kernel qualification took 11.68 seconds.
The failed integration qualification took 6.86 seconds.
The successful larger-grid qualification took 10.77 seconds.
These costs are separate from the paired material time and remain part of study evidence.
Software development, review, and dependency installation time are not included in these solver measurements.

## Numerical evidence

The paired reader accepted both nine-point bisections.
Their classifications and iteration counts match.
Their returned scalar Z values and finite gap values have identical bits.
Both hot paths use the documented NaN threshold sentinel.
Every printed iteration row matches.
The printed rows are rounded; they are not a saved full-vector trajectory.

| Temperature (K) | Iterations on both paths | Original point time (s) | Cached point time (s) |
|---:|---:|---:|---:|
| 4 | 49 | 11.641 | 11.369 |
| 16 | 746 | 8.871 | 7.635 |
| 10 | 66 | 6.903 | 7.025 |
| 13 | 124 | 7.071 | 6.890 |
| 14.5 | 268 | 7.559 | 6.913 |
| 15.25 | 809 | 9.838 | 7.315 |
| 15.625 | 3035 | 18.282 | 9.013 |
| 15.4375 | 1972 | 14.192 | 8.319 |
| 15.53125 | 44156 | 187.743 | 39.826 |

The 10 K point did not improve in this observation.
The largest benefit occurs at the long near-transition solve.
The earlier kernel tests checked every vector component on 192 declared cases.
All those comparisons had identical Float64 bits.
Those tests do not export the full vectors for independent numerical replay.

See [the paired audit](result-001/COMPARISON.json), [study receipt](result-001/RESULT.json),
and [independent review](RESULT_REVIEW.md).
The source commit used for execution was `e935067`.
The frozen source manifest hash was `dac3115ad2dd211c12ce728a0db503f2397564af7c2145d811c8d254271cc97d`.

## Memory and storage scope

The complete process's maximum individual-child RSS was 1,675,984,896 bytes.
That high-water measurement is cumulative across both arms in one Python process.
Use the separately sampled descendant values for the per-arm comparison.
Sampling can miss brief peaks and includes monitoring children.
Memory warnings remained advisory.

The retained cache arrays use about 17.5 MiB near the transition.
At 4 K, they use 263.7 MiB because the grid is larger.
Their storage grows with the square of the number of frequencies.
This is a measured time-memory tradeoff, not a claim of universal memory efficiency.

The study used 27,304,773 output bytes before its final receipt and archive packaging.
The checked input archive adds about 1.9 MB.
All retained files remained below the combined 64 MiB threshold.
Original input copies remain on the host.
Git retains their checked archive instead of duplicate vendor trees.
No failed file or unique result was removed.

## Verification and limits

Thirty-one focused Python tests passed.
They cover the reference, portable supervisor, paired reader, cancellation, and shared output control.
The repository package build passed on the committed source.
The typecheck still reports one pre-existing missing metadata annotation in `environment.py`.
That file is unchanged from main in the checked commit.
See [the source checks](FINAL_SOURCE_CHECKS.json).
Verbatim generated upstream source retains its original whitespace.

This result supports a conditional cost reduction for one specified scalar model on this host.
It does not establish experimental Tc accuracy, resolved SCTK agreement, or interaction attribution.
It does not establish a novel physical effect or a new numerical method.
An isolated temporary restore also passed the saved-data reader without Julia or a VM.
See [the relocated readback](RELOCATED_SAVED_READBACK.json).
This checks archived evidence, not a new solver installation.
A separate-machine installation and redistribution review remain necessary before public release.

The next performance test should measure how much time comes from repeated process startup.
A single persistent Julia process could preserve independent physical starts while reusing compiled code.
That change needs its own frozen comparison and stale-context tests.
The resolved Nb interaction study remains separate and incomplete.
