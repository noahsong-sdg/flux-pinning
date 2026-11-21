# Independent decision-contract result review

Decision: **PASS for this checked, model-conditional Nb decision record and repeated local equivalence.** No general materials prediction, physical validation, or user-benefit claim follows.

I independently ran the unchanged current-v2 saved reader on `fresh-pair-001`. It accepted all 18 points and exactly reproduced `AUDIT.json`. The original and cached arms match in temperatures, native classifications, scalar Float64 bits, iteration counts and printed-row hashes. Both give the operational bracket **15.4375–15.53125 K**, width 0.09375 K. The final hot-threshold point uses 80,134 iterations. Full nonlinear vectors are not saved; their equality is not claimed.

Calling `tc.assess` independently reproduced the entire saved `DECISION.json`. The declared thresholds give:

| Threshold | Decision |
| --- | --- |
| 12 K | above |
| 15.5 K | unresolved |
| 16 K | below |

Equality to either bracket endpoint remains unresolved, as the boundary regression checks. This bracket reflects the registered termination rule and input model. It is not an experimental uncertainty interval or a claim of physical accuracy.

## Sources, completion and tests

All five interface source pins match reviewed bytes. All 32 unchanged reference pins match current bytes and the fresh outer source map. The generated solver, module and entrypoint hashes, qualification context, runtime flags and single Julia/BLAS threads passed the existing reader. The outer receipt is accepted, has benchmark phase, and embeds the exact two saved process receipts. I additionally verified their actual arm/output/qualification command paths.

`python3 -B -m unittest -v test_contract` passed all seven tests in 0.465 seconds. The cancellation tests cover actual harmless-controller cleanup/reap and cancellation during process startup. Missing/failed/stale outer receipt and changed-arm fixtures refuse decisions.

I also reran the 15-case deterministic challenge. All expected outcomes match `CHALLENGE.json`: the valid declaration passes and 14 invalid cases refuse. Temporary paths in diagnostic reasons differ on replay. The challenge's saved-result fixtures use the previous accepted pair; fresh-pair validity is checked separately above. These are known development fixtures, not held-out or blinded agent evaluation.

The profile accepts only the exact known Nb spectrum and explicit declarations. Provenance is checked for presence, not independently established by the wrapper. Input identity does not certify the author's normalization convention. Unsupported materials or parameter profiles are refused.

## Cost and resource scope

Original elapsed: **430.9454781250097 seconds**. Cached elapsed: **100.0753256669268 seconds**. The observed ratio is **4.30621110**. The whole controller took 531.1020075832494 seconds, including its saved audit. Child CPU was 450.59067 and 104.096729 seconds. Output was 19,419,896 logical bytes.

The fresh pair repeats local operational equivalence with a similar timing ratio. It remains one fixed-order original-then-cached observation on the same host and installed depot. `HOST_BEFORE.json` records AC power and the intended absence of chat-started concurrent tests/builds; it is not a continuous host-load or power audit. User applications stayed open. General speedup claims still require broader controlled measurements.

Sampled descendant RSS peaks were 2,819,031,040 and 2,732,163,072 bytes, from 1573 and 366 samples, with no observation errors. Both raw individual-child high-water fields equal 2,817,114,112 bytes because that accounting is cumulative; the cached value is not an independent cached peak. No memory improvement is established.

Both arms exited zero and record the Darwin no-live-group-members cleanup case. Both recorded PIDs were absent at review. Their elapsed intervals are below 1200 seconds, and the whole interval is below 2400 seconds. The pinned runner retains point admission/deadline and shared polled output/free-space checks. Polling is not a quota or continuous resource proof; preflight and receipt/cleanup tails are outside a hard whole-process deadline guarantee.

The native-v2 100-point spectrum preprocessing and mixing floor 0.6 differ from historical v1's 1000 points and floor 0.5. This decision record does not attribute the cross-version bracket difference to either change.

## Evidence hashes

- `SOURCES.json`: `1ca7b05692375693de412b580817390a6a4d7333f91ef01159a081d586dc4541`
- `DECISION.json`: `7b1844e4b98f6ba39877e62ec74d2edb821de8272bb91a8f19d6daa706f1a50c`
- `CHALLENGE.json`: `851bf7ad5e7bd02cc09f92fc14e6045cd2da2985cc58995ddcde4a49c8e2f8c5`
- `fresh-pair-001/RESULT.json`: `c35fd0d915a592874005e42464dc366297cb5cde723ce01999e2851bb3664886`
- `fresh-pair-001/AUDIT.json`: `01f0f48a4b6f99d370710183fef96c558bfe6002a4d2cd2097c4db98d7374f5c`

No simulations, Julia execution, or frozen reference changes were performed for this review. Tests ran only after parent confirmed timing had finished. Required repository build/typecheck are parent-owned and are not certified by this focused result receipt.
