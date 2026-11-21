# Independent exact-reuse qualification review

21 November 2026. **PASS for the specified kernel-only equivalence and measurement gate.**
This review read saved files and sources. It reran no numerical kernel or nonlinear solver.

All five experiment pins, all 46 reference pins, and the qualified supervisor identity match the frozen sources.
The command uses the pinned Julia project and qualification script.
The saved runtime is Julia 1.10.10, one Julia and BLAS thread, and ILP64 OpenBLAS.
The native conversion gives mu_ME 0.2908080928150608 at cutoff 9,000 meV.

The saved comparisons contain exactly the 144 unique registered combinations.
They cover three temperatures, four gap shapes, four Coulomb weights, and three mu values.
Every record has zero maximum absolute error and equal complete-output hashes.
The sealed script checks both full vectors' UInt64 representations and finite components before recording each result.
Its successful exit also follows the cache, ownership, context-change, dimension, and nonuniform-grid assertions.
Thus this is evidence for the registered finite qualification set, not a proof over all possible inputs.
Full response vectors were not exported for a separate vector-by-vector replay in this review.

## Measurements

| T (K) | Frequencies | Original allocation/call (B) | Cached allocation/call (B) | Retained cache arrays (B) | Original/cached 50-call time ratio |
|---:|---:|---:|---:|---:|---:|
| 10 | 1,663 | 158,053,792 | 108,704 | 44,262,408 | 4.723 |
| 15.53125 | 1,071 | 66,284,320 | 70,816 | 18,361,224 | 5.341 |
| 16 | 1,040 | 62,502,048 | 68,768 | 17,313,920 | 5.408 |

Each timing set contains five rounds of ten calls per path, with the specified alternating order.
The saved aggregate times reproduce the ratios above.
Warmed cache builds took 0.010311084, 0.004830250, and 0.003826250 seconds, respectively.
Build allocation was 179,671,648, 75,133,920, and 70,845,664 bytes.
That construction cost is separate from retained cache storage and per-call allocation.

The supervised command took 11.663788208 seconds; the recorded interval was 11.677550500 seconds.
The final output occupies 48,978 bytes, within the 64 MiB polled threshold.
The receipt records the qualified zombie-only process-group cleanup outcome.
Maximum individual-child RSS was 1,702,871,040 bytes, or 1,623.98 MiB.
This whole qualification includes constructors and context-copy tests, not an isolated production iteration.
Memory remained advisory. No sampled group-RSS series was retained.

## Claims and next gate

The measurements support substantial allocation reduction and faster warmed calls for these fixed kernel workloads.
They do not establish a nonlinear material-run speedup or a reduction in whole-process peak RSS.
An integrated solver must retain its mixing, Coulomb ramp, stopping rules, and output behavior.
A literal-copy integration and prospective matched-bracket review remain separate gates.

The bracket's 4 K endpoint has a larger grid than the three contexts qualified here.
Retained cache storage grows quadratically with grid size; the 18.36 MB near-onset value is not a whole-bracket maximum.
Account for cache construction, larger grids, retained reference data, and compilation in any integrated comparison.
No optimized material solve is authorized by this saved-output review alone.

Evidence SHA256:

- `SOURCES.json`: `178f0efce356574e0073279fd60b409818f5e3c36ae5d2dbdb77771b5ef6843b`.
- `result-001/RESULT.json`: `e6efda5ab521fa4a301ee94b8f68a116a93bd7fe5561d2e2cb95fe6bd43936f4`.
- `result-001/MEASUREMENTS.toml`: `9dd71378fdd6803cb376562c93d7a9f8310ccb3834942f28bdb2e9aaa1aed575`.
