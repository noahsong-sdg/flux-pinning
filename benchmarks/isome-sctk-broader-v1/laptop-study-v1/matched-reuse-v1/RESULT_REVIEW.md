# Independent paired-result review

PASS for the saved operational bracket comparison. This review ran no Julia code or material simulation.

## Evidence checked

The executed commit is `e93506784f640806cf9fadb294ad261225b6d0d0`. All ten current source pins match that commit and `SOURCES.json` SHA `dac3115ad2dd211c12ce728a0db503f2397564af7c2145d811c8d254271cc97d`.

The independent command `python3 -B compare.py result-001` passed. Separate Python checks verified both copied source manifests, all 18 point runtime records, raw summaries, cleanup records, and resource bounds. No Julia process remained at the checked snapshot.

Each saved runtime records Julia 1.10.10, one Julia thread, and one BLAS thread. The cached runtime binds the algorithm variant and exact generated function. Independent reconstruction confirms the three declared edits to the pinned 313-line native solver body. The original native solver remains unchanged.

Both arms retain the same frozen scalar Nb parameters. These include cutoff 9000, Coulomb input 0.3, physical converted Coulomb value 0.2908080928150608, and scale 10000. The iteration cap is 100000, convergence setting is 1e-5, and minimum gap is 0.01. Both use the same converted spectrum and command-bound input path.

## Numerical result

Both readers accept the operational bracket **15.53125–15.625 K**, with width **0.09375 K**. The complete temperature, classification, and iteration sequences agree:

| Temperature (K) | Classification | Iterations |
| --- | --- | ---: |
| 4 | cold | 49 |
| 16 | hot | 746 |
| 10 | cold | 66 |
| 13 | cold | 124 |
| 14.5 | cold | 268 |
| 15.25 | cold | 809 |
| 15.625 | hot | 3035 |
| 15.4375 | cold | 1972 |
| 15.53125 | cold | 44156 |

All finite saved gap and Z scalar values match as Float64 bits. Both arms use the same hot-point NaN sentinel. All printed iteration rows agree. The comparison validates runtime input and output paths before excluding path differences.

Full nonlinear vector trajectories were not saved. Printed row equality therefore does not prove bitwise equality of every internal nonlinear vector. The separate kernel qualifications supply full-vector equality evidence for their tested cases only.

## Time, memory, and limits

| Measure | Original | Cached |
| --- | ---: | ---: |
| Arm elapsed time (s) | 272.149492708 | 104.358287042 |
| Child CPU time (s) | 284.190476 | 108.276205 |
| Reported individual-child high-water (bytes) | 1233584128 | 1675984896 |
| Peak sampled descendant RSS (bytes) | 1235288064 | 1678426112 |
| RSS samples | 993 | 381 |

The elapsed-time ratio is **2.607837867**, a **61.65%** reduction in this pair. Both elapsed measures include their arm's startup, compilation, and cache construction where applicable. They exclude installation and downloads from the shared, installed depot.

This is one observation on one host, with the original arm first. It does not establish a general speedup across hosts, orders, or workloads. Cached memory use was higher. Individual-child high-water is cumulative across children in this Python process; the separate sampled RSS series provide additional arm-specific evidence. Neither measure is an enforced memory cap. Both sampled series report no observation errors.

The paired wrapper elapsed time was **376.673315334 s**, within 2400 s. Each arm was below 1200 s, and every point was below 420 s. The saved run reported 27304773 output bytes before its receipt. The checked tree, including later archives, contained 29239964 bytes, below 64 MiB. Disk checks are polled thresholds, not a filesystem quota. Source preflight and receipt tails remain outside the checked build/run budget.

All 18 cleanup records report the qualified Darwin outcome `permission_denied_but_no_live_group_members`. This is a validated zombie-only group census, not successful delivery of a signal to a live group.

The preserved failed qualification took 6.856541375 s. The successful qualification took 10.774440292 s. These engineering costs are separate from the paired arm ratio. No total project cost is inferred from these three wrapper timings.

## Preservation and scope

All three study archives passed full member/hash checks against their archive manifests and preserved source copies. Each contains 99 files. The failed first qualification remains preserved. No production source or prior result was changed by this review.

This result reproduces the specified IsoME scalar operational bracket. It is not experimental Tc validation, completion of the focused Nb interaction contrasts, or completion of the broader material study. Relocation uses an installed shared depot; it is not clean-machine qualification. Input publication rights remain a separate review.

## Saved evidence

- [Paired result](result-001/RESULT.json), SHA `3d685e1a637385f040f5a915adfd8744ead6ffa505a902e7d91b24341e40c4b7`.
- [Saved comparison](result-001/COMPARISON.json), SHA `c6e8531e677621686c5edc952b5542ef46d4c45d6ab387ebb7e497224e99869b`.
- [Original result](result-001/original/RESULT.json), SHA `e18dea2a34747455ab29e2f147502e3d2a0e50f837fb9c837181c4aedc25bbe9`.
- [Cached result](result-001/cached/RESULT.json), SHA `f7dbaad8c7ff705854b6edd406634f3a7daf2e902b9b6b9d810e034c67b21591`.
- [Qualification review](QUALIFICATION_REVIEW.md) and [material plan review](PLAN_REVIEW_003.md).
