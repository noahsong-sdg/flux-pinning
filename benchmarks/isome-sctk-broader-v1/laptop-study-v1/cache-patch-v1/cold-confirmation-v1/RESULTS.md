# Generated cold-state check

Status date: 21 November 2026. Root and independent saved-result checks passed.
Read [the independent review](RESULT_REVIEW.md). No new physical benchmark was run.

The first generated test reached only hot-state termination.
This separate check tests the missing cold-convergence branch.
The completed first test, its source pins and its review remain preserved.
All production files in this candidate are byte-identical to that first candidate.
Only tests were added.

The generated spectrum has constant amplitude 0.5 on the same 1–10 meV grid.
The two temperatures, 2 K and 3 K, were fixed before execution.
The controls and exact comparison criteria did not change.
Both temperatures reached the native convergence message with a finite gap above
1e-5 meV. No case used the small-gap termination rule.
Default and cached scalar bits and nonempty iteration rows agree exactly.
The default also agrees with the pinned original solver function.

Two test groups passed 48 assertions in total, plus three runtime assertions.
The one batch took 31.101 seconds, below the 180-second bound.
It exited with zero status and verified cleanup.
Peak sampled descendant RSS was 1325858816 bytes, about 1.235 GiB.
All 114 memory samples succeeded. Saved output is about 22 KiB.
Memory stayed advisory, and disk and physics rules stayed unchanged.
There was no retry or parameter adjustment after execution.

A clean seven-file patch application reproduces this candidate exactly.
The patch includes the same production change and two generated regression files,
plus their inclusion in the upstream test entry point.
The public generated tests need no Nb data or private baseline path.
The local harness separately reads the pinned original for the extra baseline comparison.

This closes cold-branch coverage for these two generated cases.
It does not add a physical Tc bracket, establish a general speed gain,
run the full upstream suite, or qualify a second host.
The full integrated Nb pair and the applicable upstream suite remain release gates.
No issue, PR, or publication was sent.

[README.md](README.md) gives patch application commands.
[PLAN.md](PLAN.md) records the fixed cases and criteria.
[The saved host receipt](test-001/supervisor/HOST.json) records command and resources.
