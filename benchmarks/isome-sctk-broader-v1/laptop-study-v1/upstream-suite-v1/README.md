# Released IsoME suite comparison

Read PLAN.md first. The plan keeps the released six cases and all their assertions.
The source pin is 9a203166ac1f65973545c58b10f42a86d5cd46ad.
INPUTS.json records the public file URLs, Git blob identities and SHA256 values.
All three files and the released test file are retained unchanged.
No author data request is needed. Redistribution rights are not certified here.

This is a compatibility test for the opt-in cache patch with its default off.
It is different from the previous explicit-mu nine-point Nb integration test.
This does not validate experimental Tc or complete the six-material programme.

Run from this directory after independent plan review and actual disk admission:

```sh
python3 -E -B -S -m unittest discover -v
python3 -E -B -S run.py baseline \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
python3 -E -B -S read_results.py baseline
```

Obtain independent saved baseline review before the patched arm.
Stop if the baseline fails, times out, lacks completion or has numerical-failure markers.
Do not retry automatically or substitute another model.

```sh
python3 -E -B -S run.py patched \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
python3 -E -B -S read_results.py compare
```

Each invocation has a 1800-second cap, including its cleanup reserve.
Use two separately supervised batches. Total numerical allowance is 3600 seconds.
The shared study cap is 64 MiB. The free disk floor is 1 GiB.
Memory is advisory. No application is closed by this runner.
The existing reviewed supervisor handles deadlines, cancellation and process cleanup.
The source hashes are checked before and after execution.
Existing result folders cause refusal. Preserve incomplete or failed outputs.

The direct suite include is unchanged. Native testMode hides normal output files.
The full console, runtime binding and six-test completion record are retained instead.
Source/default checks establish cache selection. No extra mutable argument snapshots
or full nonlinear vectors are recorded. Printed numeric iteration rows are compared exactly.
Native assertion compatibility and reported numerical health remain separate outcomes.

Status: offline reader tests pass. No Julia calculation has started.
Independent source review passed. Disk admission and fresh process tests remain pending.
