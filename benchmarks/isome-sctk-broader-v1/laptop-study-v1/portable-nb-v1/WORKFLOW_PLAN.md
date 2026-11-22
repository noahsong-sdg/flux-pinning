# Relocated Nb workflow check

Freeze this comparison before the relocated numerical run.

## Question

Can the copied, checked interface run the qualified Nb task without edits to scientific source?
Does its decision record agree with a direct reading of the same saved solver evidence?

Use the existing thresholds: 12 K, 15.5 K, and 16 K.
Use the existing profile and its finite-gap operational stopping rule.
Do not replace it with the newer linearized criterion.
The old result is known. This is not a blinded numerical prediction.

## Procedure

1. Build the package into a new location outside the research checkout.
2. Use the declared Julia executable and a separate copy of the existing dependency store.
3. Validate the copied input contract and source hashes.
4. Run a fresh qualification at the new path. Do not rewrite or reuse old path-bound receipts.
5. Use the copied checked CLI to run one original/cached pair with that qualification.
6. Use the copied independent reader directly on the same saved pair.
7. Derive above, below, or unresolved from that reader's bracket at the three frozen thresholds.
8. Compare the independently derived decisions with the CLI record.

Above requires the entire bracket above the threshold.
Below requires the entire bracket below the threshold.
Equality or overlap is unresolved. A failed qualification, solve, or reader check refuses a decision.

No source edit or manifest-path rewrite is allowed after registration.
Record commands, source identities, return codes, timestamps, and any manual intervention.
Keep partial and failed outputs. There is no automatic retry.
The qualification and pair retain the original time, disk, and advisory memory policies.

## What this can establish

A pass supports same-Mac source relocation and consistent decision serialization.
The module must load from the copied vendor path.
The new receipts must bind the copied entry points and qualification.
Historical provenance strings must be labeled as historical, not available local dependencies.

The dependency store is copied from an existing installation.
There is no claim of a fresh installation, second host, new operating system,
or filesystem-enforced denial of access to the old checkout.
The original and cached routines share the same pinned physical model.
They are not two independent theories or experimental references.

Both assessment routes use one saved physical run.
This avoids duplicate compute, but it does not measure two independent end-to-end workflows.
Do not claim agent benefit, fewer user errors, faster task completion, or deployment savings.
Those claims require a separate same-task user or agent comparison with prospectively fixed tasks.
The direct route is the pinned native-runner and reader path, not the upstream default CLI.

## Exact invocation and historical check (before numerical execution)

Use `PYTHONDONTWRITEBYTECODE=1` for the entire process tree. The checked CLI
starts a Python child. The parent `-B` flag alone does not apply to that child.
This preserves the immutable bundle without a source change.
For step 5, use `decision-contract-v1/tc.py run`, with the explicit new
qualification, Julia, depot, output, and the three thresholds. This supersedes
the direct runner example in PLAN.md for the paired phase.

After the new reader accepts the pair, compare its `bracket_K` and full `points`
records with `decision-contract-v1/fresh-pair-001/AUDIT.json` in the original
study. Require exact equality for the retained scalar bits, iteration counts,
and trace-row hashes. This is a known-result repeatability check. The old audit
is a comparison reference only. The relocated solver does not use it.
A mismatch is reported as a failed repeatability check, without a retry.
