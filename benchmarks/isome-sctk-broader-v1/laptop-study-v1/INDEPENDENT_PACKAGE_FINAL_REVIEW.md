# Independent final package review

21 November 2026. This is a delta to [the preserved first review](INDEPENDENT_PACKAGE_REVIEW.md). No material simulation or Fortran rebuild ran during this independent review.

## Decision

**PASS for the standalone synthetic macOS qualification and its saved relocation evidence.** This does not approve a material solver, production speedup, Linux compatibility, full Tc reproduction or completion of the Nb attribution study.

The corrected runner addresses the demonstrated expired-admission and process-identity defects. The output control is correctly described as a polled stop threshold, not a filesystem quota. The wall budget must likewise be read as a checked build/run budget, not a guaranteed whole-process cutoff: source preflight precedes its clock; cleanup has separate bounded waits; final verification is checked around its work; receipt serialization follows the measured interval. None of these intervals approached the budget in the saved final run.

## Independent checks

- `python3 -B -m unittest -v test_run.py`: **13 tests PASS in 0.792 s**. Coverage includes changed source, payload mismatch, failed command, expired admission, disk admission, post-exit time, direct-child timeout, early-exit leader with descendant, zombie-only EPERM, live-group EPERM, malformed/timed-out census, bounded cleanup wait and existing output protection.
- Python AST parsing: `run.py` and `test_run.py` both PASS. No full production build or typecheck applies to this Python/Fortran fixture-only packaging change; the root's final relocated Fortran build is checked as saved evidence below.
- All **11 bundled Fortran source hashes** and license hash match. All 11 source files also match the recorded retained origins. The manifest hash and runner hash match `sample-output-final/RESULT.json`.
- All **four final payloads** are 1,212,928 bytes. They share SHA-256 `389b2bc8c9e55e1d071813f06fe1ab9a2e0baf051545525255f18e70940a7339`.
- The final saved result is `bitwise_synthetic_equivalence_passed`: **2.787840333301574 s**, **71,499,776 bytes** maximum individual-child high-water RSS, and **7,558,174 output bytes before receipt**. Seven compiler/build commands plus four fixture runs give eleven invocations. This is not combined process-tree memory. Memory remains advisory.
- Every final saved invocation records cleanup as `permission_denied_but_no_live_group_members`. This is an explicit successful zombie-only census result, not a claim that SIGKILL was delivered.
- Local links in the inspected Markdown files resolve. The updated sleep paragraph correctly separates the observed Al sleep/wake incident from uncompleted controlled sleep/recovery coverage. Nb input counts, incomplete B/C/D attribution and finite budget remain consistent with the readiness report.

## Why the fixes are coherent

The original loop could reap its leader before signalling the group. The same number could then lose its ownership meaning. `waitid(...WNOWAIT)` now reserves that PID through cleanup. Darwin EPERM is ignored only after a successful, bounded full process census finds no live member of the exact group. Malformed, timed-out or live-member observations fail. The leader is reaped in `finally`, with a two-second timeout.

Time and disk checks now precede launch, follow child cleanup and surround final verification. Old output remains immutable by exclusive directory creation. These changes stay inside the qualification runner. They preserve pair expressions, fixture data, physical criteria and production files. They are smaller than introducing a new material orchestration layer.

## Final wording limits

The final wording corrections were reopened and verified. The text now describes four fixture runs, the checked build/run budget and its preflight/receipt tails. The long paragraphs were split. No remaining blocking finding applies within the synthetic qualification scope.

Short prose and defined terms support the requested STE-style presentation. This review does not certify the complete ASD-STE100 vocabulary. The earlier literature spot checks remain limited to framing and do not establish novelty.

## Exact inspected versions

- `portable-kernel/run.py`: `c8e03d4b756cfee3fe148450ab9cb3d0ecbde3f71e9cc6794956184ce1fe356d`
- `portable-kernel/test_run.py`: `031f7d18292729bbf304582401fe2dca0673384700a2b190ffd708fc1a4ae170`
- `portable-kernel/SOURCE_MANIFEST.json`: `37b6d8ed2de24dec153e55e50f01b9ddf944bf001a1a873d9977802b5a5cd30d`
- `portable-kernel/sample-output-final/RESULT.json`: `4334434c37e31184d6314b6c298872b19ad6fb78e3514897997f030c85c8f3d9`
- `LAPTOP_COMPUTE_REPORT.md`: `cc25f4378694993a8940e8da0777fa67b4e83d9e2317eb12d0fcf60c3d59b695`
- `NB_INTERACTION_REPORT.md`: `b5e15071e7a60ba40b07b64647aa24fda3e2656cdccf6a5ce000eb4a9c5a8b09`
- `NUMERICAL_RELIABILITY_REPORT.md`: `6da229a2a7603caf8c20e81e12d6449f37b3aa5afb64aef30e1951f3eb5c58c1`

Final documentation readback: `portable-kernel/README.md` SHA-256 `aad1b12566b68991ffe00496432ace8782ae7dc1c865bda29da9d00dd3d98212`. All inspected local links still resolve. The runner remains `c8e03d4b756cfee3fe148450ab9cb3d0ecbde3f71e9cc6794956184ce1fe356d`.
