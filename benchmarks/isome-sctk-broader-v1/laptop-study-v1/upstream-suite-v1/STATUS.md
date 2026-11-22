# Released-suite preparation status

The bounded plan and implementation passed independent source review.
No Julia process or suite calculation has started.
The baseline must run before the patched default.
Read PLAN_REVIEW.md for the conditional launch gate.

## Evidence checked

The complete released test is 8,960 bytes. Its Git blob is
4ca62b402732b549a74de5a22acd5c53f5f6de5e.
All three public physical input files match their byte lengths and Git blob hashes.
Their unique size is 7,496,346 bytes. Both arm copies are retained.
The baseline source matches the pinned release.
Patched production bytes equal the accepted integrated candidate.
All 60 source pins passed. Eight reader tests and three Python syntax checks passed.
Independent review repeated those checks and accepted the registered scope.

The first reader fixture used an unresolved macOS temporary path.
The real driver emits a resolved path. The fixture now does the same.
Two fixture tests failed before that correction; the failure record is preserved.
The reader and production checks were not relaxed.

The final package build passed on a separate copy of tracked source verified against HEAD.
Type checking still fails on the existing missing metadata annotation in environment.py:17.
Exact commands and logs are in final-checks/.
The user's dirty source files remain unchanged.
The staged whitespace check reports existing whitespace in released source and data files.
Its log is retained. Do not normalize these pinned bytes to silence that check.

## Current launch hold

Free disk fell from about 990 MiB to about 200 MiB during preparation.
This study contains about 15 MiB, mostly two copies of the public inputs.
No cause is established for the larger free-space change.
Keep the 1 GiB launch reserve and 64 MiB aggregate study threshold unchanged.
Memory remains advisory. No app was closed. Obsidian remains open.

The existing supervisor tests attempted under this condition had two passes,
two failures and one error. The disk guard refused child launch.
This does not qualify the process tests as passing.
Preserve SUPERVISION_CHECK_BLOCKED_001.json and rerun all five tests after space recovery.

The storage audit found only about 106 MiB of verified duplicate binary fixtures.
That cannot restore the required reserve. No duplicate was deleted.
No safe large temporary environment was found.
Codex maintenance ran in report mode only. No history, database or runtime was changed.
The history database grew only about 213 KiB in the sampled interval.
That does not explain the observed larger disk change.
Downloads listing is blocked by macOS. Blocked access does not mean an empty folder.
No access restriction was bypassed.

## Resume procedure

Restore at least 2 GiB of free space for admission headroom.
Recheck free disk, all 60 source pins and absence of an owned solver run.
Record the qualified Julia binary hash, copied-depot identity and actual launch arguments.
Rerun all five supervisor tests and require them to pass.
Then run one supervised baseline invocation, capped at 1,800 seconds.
Stop on timeout, failed assertions, incomplete evidence or native numerical-failure markers.
Obtain independent saved baseline review before any patched invocation.
No new model, scientific threshold change, publication or paid compute is authorized here.
