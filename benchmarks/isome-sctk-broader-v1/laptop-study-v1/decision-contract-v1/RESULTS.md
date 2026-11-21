# Checked decision record: local result

## Result

The additional real-input Nb pair passed the unchanged numerical checks.
Both arms returned 15.4375–15.53125 K. The width is 0.09375 K.
All nine temperatures, scalar encodings, iteration counts, and printed iteration rows match.
The earlier qualification contains 144 bitwise full-vector kernel comparisons.
Full nonlinear solution vectors were not saved in the material run.

| Measurement | Original | Cached |
|---|---:|---:|
| Arm time, including loading and output | 430.945 s | 100.075 s |
| Peak sampled descendant RSS | 2.625 GiB | 2.545 GiB |
| Memory sampling errors | 0 | 0 |

The observed time ratio is 4.306.
The full pair took 531.102 seconds and retained 18.52 MiB of runner output.
The two Julia processes ran sequentially on this Mac.
No test suite or build from this chat ran during timing.
User applications stayed open. AC power was observed before the run.
Read `HOST_BEFORE.json` for the host observation.

The previous fixed-order pair measured 433.960 seconds and 100.569 seconds.
The repeat supports a local cost reduction for this specific workflow.
Both pairs ran original first. They do not remove execution-order effects.
The changed memory order between pairs does not establish a memory improvement.
RSS is sampled process memory, not total system memory or a complete allocation profile.
No general speedup across materials is established.

## Interface decisions

The CLI checked the input profile and existing saved-data evidence.
It returned these model-conditional statements:

| Selected temperature | Decision |
|---|---|
| 12 K | Bracket is above |
| 15.5 K | Unresolved |
| 16 K | Bracket is below |

These temperatures were selected before the fresh run.
They exercise the interface. They do not define an engineering application.
The bracket follows the native iteration and minimum-gap rules.
It is not an experimental uncertainty interval or a full-equation residual certificate.

## Checks

Seven new tests passed. These include cancellation before and after controller startup.
Fourteen existing current-scalar tests passed.
All 15 known development challenge cases gave the required accept or refuse result.
The stale manifest and missing or failed completion receipts are rejected.
Changed iteration evidence is rejected by the existing reader.
The new source hashes stayed unchanged through execution.

The tracked package build passed in a temporary checkout.
The tracked package typecheck failed on the existing `metadata` annotation issue.
Read `PACKAGE_CHECKS.json`, `build.log`, and `typecheck.log` for exact commands and results.
This package check excludes unrelated working-tree edits. New CLI tests run separately.
The failed typecheck prevents a claim that all repository checks pass.

## What remains open

The input contract supports only the qualified Nb profile.
Hashes and declarations do not independently certify input physics or author normalization.
The challenge is a known development set. It has no agent or expert baseline.
We have not demonstrated user benefit, new material predictions, or interaction attribution.
The six-material native study remains incomplete and paused.

The next useful test is a held-out workflow comparison with official tools.
Use matched information and budgets. Count false accepted conclusions and expert corrections.
Audit complete public inputs before adding materials.
The existing roadmap also requires a second host and an input redistribution review.
No results were published and no upstream issue was sent.
