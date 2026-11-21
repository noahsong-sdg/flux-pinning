# Independent decision-contract preflight

Decision: **HOLD pending two narrow interface corrections.** The unchanged native-v2 numerical path remains qualified.

I traced `tc.validate` through the exact manifest profile, spectrum hash and reference source pins. `tc.assess` uses the existing independent qualification/pair reader. Its strict boundary rule is coherent: equality to either endpoint remains unresolved. The interval is operational and model-conditional. The plan correctly limits this interface to one known Nb input; it does not establish author normalization, physical accuracy, general prediction, or user benefit.

Independent command: `python3 -B -m unittest -v test_contract`. All four tests passed in 0.162 seconds, including the 15 known development fixtures. These passing tests do not cover the two failures below.

## Required corrections

1. **A missing or failed outer result can still return a decision.** `tc.assess` reads valid arm artifacts through `reference.inspect`, but never checks `output/RESULT.json`. I reproduced this by copying the accepted pair, deleting only that file, and obtaining `checked-operational-bracket`. The smallest fix checks the outer accepted benchmark result, source map and exact embedded process receipts. Add missing-result-file and failed-outer-result regressions. Do not modify the frozen numerical reader.

2. **Cancellation can orphan the new CLI's controller.** `tc.run` starts the existing controller with `subprocess.run`, but installs no SIGTERM forwarding. Terminating only the CLI can leave its controller alive; Julia belongs to the controller's separate owned session. Forward cancellation to that controller and wait/reap it, allowing its existing handler and `stop_owned` path to clean Julia. Verify this with a harmless fake controller and saved cancellation acknowledgement; no material solve is needed.

The provenance declaration is currently checked for presence only. Its values are not independently validated by this wrapper. Preserve that distinction in public claims: exact known input identity and explicit declared assumptions are supported, general provenance or normalization certification is not.

No simulations or frozen reference edits were performed for this review. Do not run tests during the timed pair. A revised source review must clear these two interface blockers before launch.

## Corrected source gate

Final decision: **GO for the one registered additional pair.** The two blockers above are resolved; their initial findings remain here as review history.

`tc.assess` now requires an accepted outer benchmark receipt with the current source map. It also requires that both embedded process receipts equal the actual arm receipts. Missing, failed, stale-source and changed-arm cases refuse a decision. This closes the reproduced path without editing the frozen numerical reader.

`run_controller` now installs signal handlers before spawning its child. Cancellation before child assignment is recorded and replayed immediately after assignment. The wrapper waits for the controller's cleanup and reap, then refuses a decision. Handler restoration also occurs if launch fails. The startup regression raises SIGTERM inside mocked process creation and verifies forwarding, wait and restoration. A separate real harmless-controller regression verifies cleanup acknowledgement and absent child PID.

Independent final command: `python3 -B -m unittest -v test_contract`. All seven tests passed in 0.396 seconds. The 15-case development challenge remains included. Strict endpoint equality remains unresolved. These tests are interface checks, not additional material results.

Reviewed SHA256 values:

- `tc.py`: `19579566f8dc8042a75a8d8d32b5ac169df8345a4830e481663d2a7828cffd0a`
- `test_contract.py`: `6b6838c208718dd5dfa64a87d1a309bf321b52a643abe20d2cd1fa1db8f1a578`
- `PLAN.md`: `7792e1f34bc0c9923fcab5fb5ad8bf435b9e47041d941260ecf2595ddc768c9c`
- `challenge.py`: `36fae800607b561e1beaf2da088f005122f3e570f44ebe662067d1fc11b1c549`
- `nb.json`: `4b521dab2cb0e5b2e107f2eacfcf2213b56c2910a15aa4b5bf90e0f355602d24`

Approval preserves the registered native-v2 physics, qualification, fixed order and resource policies. Only the completed pair and saved decision evidence may establish the result. No tests or independent compute will run during its timing. Provenance remains a presence-checked declaration backed by exact known spectrum identity, not a general provenance certification.
