# Independent persistent-process result review

PASS for this saved paired operational scalar bracket. No Julia code or material simulation was run by this reviewer.

## Evidence and numerical checks

The independent command `python3 -B read_results.py result-001` passed. Additional Python checks verified all 13 source pins against executed commit `78960d7af237e56bdc41ef8ea499d97f8604d45a`, the copied package manifest, all 18 physical parameter/runtime records, all point limits, cleanup records, and source identity. The current source manifest remains `83c78436c6be0e83a79c262ede92b9758057fa19a70b9a101ccbdaf5965cfb37`.

Both arms reproduce **15.53125–15.625 K**, width **0.09375 K**. They execute the same nine temperatures and native iteration counts:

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

All finite returned gap and Z scalar bits match. The hot-gap sentinel and rounded printed iteration rows also match. Full nonlinear vectors were not saved; these checks do not certify every internal vector in each trajectory.

The reader verifies request temperatures, sequence numbers, destinations, spectrum paths, digests, completion identities, actual parser paths, and runtime source records. All persistent requests bind PID **96398**. The generated solver bytes match independent reconstruction of the qualified transformation. Both arms use Julia 1.10.10 and one Julia/BLAS thread.

The physical settings remain cutoff 9000, input Coulomb value 0.3, converted value 0.2908080928150608, iteration allowance 100000, convergence setting 1e-5, and minimum gap 0.01. Each persistent request calls the unchanged converted worker with new arguments, parser state, and material arrays. Gap, mixing, and cache state remain local to the solve. The prior real-server reset fixture separately tested deliberate input and console poisoning; this run does not use physical warm starts.

## Time and resource interpretation

| Measure | Isolated cached | Persistent cached |
| --- | ---: | ---: |
| Complete arm elapsed (s) | 105.905297125 | 47.981174125 |
| Child CPU time (s) | 109.455997 | 49.788381 |
| Reported individual-child high-water (bytes) | 1772322816 | 1787461632 |
| Peak sampled descendant RSS (bytes) | 1775108096 | 1727053824 |
| RSS samples | 391 | 177 |

The elapsed ratio is **2.207226043**, a **54.69%** reduction in this pair. The candidate startup-to-ready component was **3.539365625 s**. It is included in the first point and complete arm time. Parsing, cache construction, compilation, request handling, garbage collection, and termination are also included. Dependency installation is excluded from both arms; both use the installed shared depot.

The root wrapper took **154.077510292 s**. This already includes preparation **0.042581167 s** and its saved-reader step **0.114229375 s**; do not add the reader again. The two outer arm timings differ slightly from their internal receipts because of controller-call overhead. The ratio above uses the matching internal complete-arm scopes.

Both arms are below 1200 seconds. Every point is below 420 seconds, and the complete root is below 2400 seconds. The first candidate point includes startup. Output before the root receipt was **19645050 bytes**, below 64 MiB. The disk threshold is polled, not a quota. Source preflight and final receipt/cleanup tails are not an operating-system hard deadline.

Both memory series have no observation errors. Memory remains advisory. Individual-child high-water is cumulative across children in this Python process; it cannot provide an independent persistent-only peak. The sampled RSS series are separate observations, not continuous maxima. Their small difference does not establish a memory improvement.

All nine isolated receipts and the persistent session record the qualified Darwin cleanup outcome `permission_denied_but_no_live_group_members`. No Julia process remained at the review snapshot. The 51-file study archive and preserved source copies passed full member/hash verification.

## Scope and evidence

This is one fixed-order observation on one host: isolated first, persistent second. It does not establish a general speedup, cross-host portability, or experimental Tc accuracy. It reproduces the specified operational scalar model, not the unresolved interaction-attribution study. No previous source or result was changed by this review.

- [Root result](result-001/RESULT.json), SHA `d8b9ac27914cb662e57fa88661de8cdf18992dc512531c4f099d44661cc51b5e`.
- [Saved audit](result-001/AUDIT.json), SHA `b44cda8968a1f59771b530a2c0b6bb0b93f9493d78a5e50340ddf707c39e5ef7`.
- [Isolated result](result-001/isolated/RESULT.json), SHA `b08e2b73fc2da3e86a43a14af4ceeb0157e0ec2c68d0a697cac02936f2b6baa9`.
- [Persistent result](result-001/persistent/RESULT.json), SHA `dbb2f99f29f9d1baf33ce6016a7dd91b1935b73b417aa88575f6dcfc78c11829`.
- [Reset qualification review](QUALIFICATION_REVIEW.md) and [material preflight](PLAN_REVIEW_003.md).
