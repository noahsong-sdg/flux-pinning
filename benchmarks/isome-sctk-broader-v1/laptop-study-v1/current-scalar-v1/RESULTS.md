# Current-version scalar cache result

Date: 21 November 2026.

## Result

One registered original-v2/cached-v2 pair passed its saved-data reader.
The [independent saved-result review](RESULT_REVIEW.md) passed.
Both arms returned the operational bracket **15.4375–15.53125 K**.
Its width is 0.09375 K.
All 18 point results passed source, parameter, termination, and runtime checks.
The two arms have identical scalar Float64 bits, iteration counts, and printed iteration rows.

| Measurement | Original v2 | Cached v2 |
| --- | ---: | ---: |
| Complete arm time | 433.960 seconds | 100.569 seconds |
| Peak sampled descendant RSS | 2.192 GiB | 2.476 GiB |
| Memory samples / errors | 1579 / 0 | 368 / 0 |
| Last-point iteration count | 80134 | 80134 |

The cached arm was **4.315 times faster** in this pair.
It saved 333.391 seconds and used 0.284 GiB more peak sampled memory.
This is a time/memory tradeoff on one host, not a general laptop guarantee.
The complete comparison, including shared verification, took 534.605 seconds.
Its logical output before the final receipt was 18.52 MiB.
The preceding parser/kernel qualification took another 33.972 seconds.
Dependency and runtime installation are excluded from both measurements.

Each arm used one process and fresh physical inputs for every temperature.
The arm timer includes interpreter loading, parsing, cache construction, nonlinear solves,
trace output, garbage collection, monitoring, and cleanup.
Both arms used compiled modules disabled.
The original arm ran first.
Focused Python tests and the tracked-package build/typecheck ran during that arm.
Normal user applications remained open.
These conditions limit precise performance attribution and repeatability.
See [the host record](HOST.json).

## What stayed the same

The source is pinned IsoME 2.0.0 commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
The local cache is byte-identical to the earlier qualified cache.
The original upstream module is unchanged.
The separate cached solver has exactly three checked edits.
The reader reconstructs those edits independently.

The input is the same unscaled public Nb spectrum.
Both arms used bare mu 0.3, electronic scale 10000 meV, cutoff 9000 meV,
constant DOS, and the native scalar Coulomb conversion.
The threshold remained 0.01 meV and the convergence setting remained 1e-5.
The cap remained 100000 iterations, with minimum iterations 15.
The Coulomb ramp remained ten iterations.
Native mixing, native spectrum preprocessing, and fresh BCS initialization were identical.
See [the frozen plan](PLAN.md) and [the raw parsed context](qualification-001/qualify/QUALIFIED.toml).

The qualification passed all 144 finite full-vector bitwise comparisons.
It also checked fresh parser state, cache ownership, repeated calls, and invalid contexts.
These kernel checks are separate from the nonlinear scalar/printed-row checks.
The experiment did not save every full nonlinear state vector.

## Why v1 and v2 differ

The v2 parser uses 100 points for this input; v1 used 1000.
The parsed coupling is now 1.3107938123955334, rather than 1.3110675267234047.
The initial gap is now 2.3046127450453913 meV, rather than 2.3043041698061617 meV.
The converted Coulomb couplings remain unchanged.
The native mixing floor is now 0.6, rather than 0.5.
These differences were declared before execution.

The v1 operational bracket was 15.53125–15.625 K.
The current bracket touches that bracket at one boundary.
Do not interpret the changed bin as a measured physical shift.
Preprocessing and mixing changed together; this experiment does not isolate their effects.
It does not change or invalidate the saved v1 implementation comparison.
Do not multiply speed ratios across the separate experiments.

## Meaning and limits

The measured gap is the lowest-Matsubara-frequency gap returned by the native solver.
The bracket uses native mixed-iterate convergence and an explicit small-gap threshold.
Its width states the search resolution, not experimental or model uncertainty.
It is not an independently certified linearized stability boundary.
See [the engineering explanation](ENGINEERING_NOTES.md).

This result supports exact reuse of fixed scalar phonon work in this current-version workflow.
It does not establish new physics, a new numerical method, or improved experimental accuracy.
It does not complete the resolved Nb interaction attribution or the six-material benchmark.
It does not measure the effect of this cache on SCTK.

## Verification and next gate

All 61 focused tests passed, including 14 current-version protocol and saved-data checks.
The tracked package build passed.
Typecheck still reports the existing missing `metadata` annotation in `environment.py`.
Package checks used tracked source `480bd0c`, which excludes unrelated working changes.
The current benchmark scripts were checked separately and executed with all 32 sealed source hashes unchanged.
See [test commands](FINAL_TESTS.json), [package checks](PACKAGE_CHECKS.json),
[qualification review](QUALIFICATION_REVIEW.md), and [raw material audit](MATERIAL_READBACK.json).

Before release, prepare a small current-upstream patch, check fresh-depot installation of
the current environment, and make the saved-data checks portable across checkout paths.
Check input redistribution rights and test another host.
Do not publish, open an issue, or send a patch without the user's instruction.
