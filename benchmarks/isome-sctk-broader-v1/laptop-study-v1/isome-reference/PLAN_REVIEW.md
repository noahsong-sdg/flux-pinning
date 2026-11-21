# Independent pre-run review

21 November 2026. **PASS for one supervised operational scalar Nb reproduction attempt.**
This review does not certify a completed calculation or a fresh-machine installation.
No material solver was run during this review.

## Evidence checked

- `python3 -B -m unittest discover -v -p 'test_reference.py'`: eight tests passed in 0.029 seconds.
- All 42 manifest payload hashes passed. All 41 declared historical origins matched byte for byte.
- The three Python files passed AST syntax checks.
- The unchanged supervisor matched SHA256 `c8e03d4b756cfee3fe148450ab9cb3d0ecbde3f71e9cc6794956184ce1fe356d`.
- An additional temporary reader fixture used all nine historical raw, parsed, and trace outputs.
  Its runtime and receipt fields were synthetic test data, not new measurements.
  The reader reconstructed the expected bracket and rejected changed temperature order and a missing point.
  The temporary fixture was removed after the check.

## Execution and scientific contract

The entry point verifies Julia 1.10.10, one Julia thread, one BLAS thread, and the loaded local IsoME module path.
The native-conversion worker and its two included historical workers are unchanged.
The environment uses a relative vendor path and pins IsoME 1.0.4 at commit `21bf3e225bae36d993979e95f0a6ebdb95c0f53a`.

The parser receives bare mu 0.30, electronic scale 10,000 meV, and cutoff 9,000 meV.
It computes effective mu_ME 0.2908080928150608 without the old fixed-coupling override.
The adapter changes only the iteration allowance from 5,000 to 100,000 after parsing.
The readers check saved arguments before and after the solve.
The spectrum matches SHA256 `c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3`.

The run starts independently at each temperature. It requires 4 K cold, 16 K hot, and seven adaptive midpoint solves.
Only nine valid points and the interval 15.53125–15.625 K pass this reproduction target.
Warnings, exhaustion, unexpected NaNs, argument changes, and failed solves cannot supply a valid classification.
The separate reader reconstructs termination, iterations, classifications, and the interval from saved files.

## Resource and failure boundaries

Each point requires a full 420-second reservation within the checked 2,400-second batch budget.
The reviewed supervisor owns the process group and retains its leader until cleanup.
Its local clock binding includes host sleep; this is not a controlled sleep/recovery qualification.
An existing output directory is rejected. Failed attempts retain partial files and a failed result receipt.
The output threshold is polled below 64 MiB. It is not a filesystem quota.
Source preflight and final receipt serialization are outside the checked solver interval.
Cleanup and monitoring tails mean this is not an independent OS whole-process deadline guarantee.

RSS observations are advisory. Failed samples remain explicit errors rather than zero measurements.
Sampled descendant RSS and maximum individual-child RSS have different scopes.
The latter can include dependency startup and monitoring subprocesses.

## Release limits and required closeout

This attempt reproduces the original operational nonlinear threshold bracket.
It does not reproduce the later largest-eigenvalue and full-residual certification merely by matching that bracket.
It does not establish experimental Nb Tc, matched SCTK interactions, or resolved Nb attribution.
Installed dependencies are reused. Their installation cost and clean-machine availability remain untested here.

After execution, independently inspect all nine saved points, source hashes, native runtime evidence, resource receipts, and failures.
Accept the operational interval only after that saved-output review passes.
Do not convert a timeout or incomplete batch into a hot classification or retry automatically.

## Reviewed identities

| File | SHA256 |
|---|---|
| `PLAN.md` | `a078f130964211a87686080b6a85c2d42eef3b522a5d5b188f3234190f69d6e7` |
| `INPUTS.json` | `dabd9b1c9d638f5a185cf827f89050e5335945d373bc645837867dff78f6b88b` |
| `run_reference.py` | `4c77cb909033ae0ce60ee838cf6573f9b14ecd874c23e21549bc6e411cdbeca1` |
| `read_results.py` | `b0fc9784b58d6ed55990352eda8c5a7061cef0ee8ec12f085ae67bffb0eeb00f` |
| `entry.jl` | `6d729e9c480eebf24f27cd77704b81fe4f0c803861c71a0888e225904ed780d6` |
| `test_reference.py` | `50f9cb647ff0739578236a06e0a48c59d853d1edb47def7f1552cb3981a7006f` |

## Cancellation delta review

21 November 2026. **PASS for the narrow prelaunch cancellation correction.**
The previous review and identities above remain historical evidence.

An external SIGTERM previously used Python's default termination behavior.
That could bypass owned-process cleanup and the failed result receipt.
The runner now converts SIGINT and SIGTERM into `KeyboardInterrupt` during the supervised run.
The exception crosses the existing process-group cleanup and failed-receipt paths.
The runner restores prior signal handlers in its outer finalization path.
This small change reuses the existing failure mechanism and changes no scientific settings.
It does not promise receipt durability after SIGKILL or repeated interruption during finalization.

Independent rerun: all nine tests passed in 0.089 seconds.
The new test sends SIGTERM to a runner with a harmless fake Julia child.
It verifies nonzero exit, a failed result receipt, the cancellation reason, and the preserved partial log file.
It executes no material solver. Both changed Python files passed AST checks.
All 46 current manifest entries passed their hash checks.
The reader, entry point, native workers, scientific plan, and supervisor are unchanged in this delta.

Current runner SHA256: `668124657e1e1a02bc0ecf615cce93838df18fa73a2457e555df9503c518f47e`.
Current test SHA256: `39c5435929e3842c5b68b9cc7c80a4f15f1312bd553557cc98d11fc57b060af8`.
