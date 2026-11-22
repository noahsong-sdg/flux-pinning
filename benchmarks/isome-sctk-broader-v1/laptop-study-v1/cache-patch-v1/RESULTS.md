# Opt-in scalar cache patch: qualification result

Status date: 21 November 2026. Native regression passed.
Independent saved-result review passed for this limited test.
Read [the review](RESULT_REVIEW.md). This is a private candidate, not a submitted patch.

## Problem and fix

The scalar constant-DOS kernel rebuilds phonon weights at every nonlinear iteration.
Those weights stay fixed within one temperature solve. Repeated construction adds
indexing work and temporary array allocation. In simple terms, it prepares the same table again.

The patch builds that table once, after the native coupling calculation.
It retains the previous subtraction and dot-product order.
The Coulomb ramp is still applied on each iteration. No physical parameter changes.
The cache is local to one solve, so another temperature gets its own table.

The new public option is `cache_scalar_phonons=true` in `arguments`.
The default is false and still calls the original kernel.
This choice avoids an unrequested memory increase. The retained arrays need about
16*n^2 bytes, plus a frequency vector. A default change would hide that trade-off.
FFT or convolution changes would require a separate numerical qualification;
this patch reuses the already tested arithmetic instead.

Explicit requests fail for variable DOS, matrix Coulomb, sparse sampling,
or the real-axis entry point. There is no automatic fallback.
The mutable input is checked at the solve boundary too.
The public keyword interface is tested. Old binary or positional struct layouts are not promised.

## Checks and measured resources

The one native test batch completed in 36.496 seconds, within its 180-second bound.
It used Julia 1.10.10 and one Julia and BLAS thread on the same Mac.
The supervisor returned zero exit and verified cleanup.
Peak sampled descendant RSS was 1800732672 bytes, about 1.677 GiB.
All 134 memory samples were obtained without an error. Memory stayed advisory.
Saved output is about 18 KiB. The disk and physics rules stayed unchanged.
This time measures regression execution and startup, not a new physical benchmark.

| Test group | Passed assertions |
| --- | ---: |
| Public constructor and unsupported requests | 7 |
| Generated full kernel vectors and ownership | 909 |
| Native default versus opt-in integration | 24 |
| Default versus the pinned original function | 24 |

Three additional runtime assertions passed.
Tests use generated inputs and exact bits, not a new error tolerance.
They cover three kernel temperatures and three grid sizes, several gap shapes,
Coulomb values and ramp weights, and repeated gap updates.
They also cover input mutation, non-aliased returned state and grid-size errors.
Native cases check two temperatures, including equality with the sparse threshold,
and an explicit early hot termination. Iteration-row comparisons must be nonempty.
All native fixtures in this first batch reached the small-gap (hot-state) termination rule.
The converged-cold termination branch was not exercised in that batch.
The separate cold confirmation below addresses this gap.
No physical Nb input or new Tc bracket was used in these tests.

Two Python syntax checks passed. A fresh exclusive build reproduced the candidate
and patch exactly. `git apply --check`, application, and six-file byte comparisons passed.
The patch changes four production files and two test files.
Production changes are 64 added lines and one removed line.
The public regression file has no dependency on the private checkout or Nb spectrum.
The local extra baseline check reads the pinned original function.
All source, environment, baseline, and supervisor dependencies are pinned before launch.

The tracked Python package build passed in a temporary directory.
The typecheck still reports the existing unrelated `metadata` annotation error at
`src/flux_pinning/environment.py:17`. New Julia source was loaded and exercised
in the native regression batch. The full repository is not claimed to pass.
Exact package commands and return codes are in [final-checks](final-checks/CHECKS.json).
The native command, limits, return code and memory samples are in
[test-001/supervisor/HOST.json](test-001/supervisor/HOST.json).

## Failures retained

The first static review found unpinned baseline/helper dependencies and a possible
empty-row comparison. Both were fixed before Julia ran.
The next rebuild found one extra final newline in the saved upstream test export.
It failed the required Git blob identity check. The canonical bytes were restored.
The failed copy and BUILD_CHECK_001.json remain preserved.
BUILD_CHECK_002.json records the successful exact rebuild.
All three plan reviews remain saved. The numerical test ran once, without a retry.
The frozen solver, source bundle, earlier results, and unrelated user edits are unchanged.

## What this supports

The integrated opt-in candidate passes a small generated regression against the
pinned original routine. This adds evidence for integration, input routing and cache lifetime.
The earlier relocated Nb result remains separate: it qualified the previous adapter
and its saved operational bracket. It is not automatically evidence for every new entry point.
No new speed, experimental accuracy, general-material or second-host claim is made here.

The released main branch still names our patch base commit, as checked through GitHub.
The full upstream physical test suite was inspected but not run in this bounded batch.
Before submission, test the integrated option on the registered Nb pair and run the
applicable upstream suite within a separately reviewed resource plan.
A second-host qualification remains open. The connected inventory has only one offline device.
No remote machine, paid compute, publication, issue or PR was started.

Read [README.md](README.md) for patch application and the memory trade-off.
The patch is self-contained for an upstream source checkout; the preparation builder
uses the pinned local study files. The MIT license is retained.
This report follows Simplified Technical English principles.
Full ASD-STE100 dictionary compliance has not been certified.


## Separate cold-state confirmation

A second prospective test uses a separate candidate with identical production bytes.
It adds generated 2 K and 3 K cold cases without changing the first test or its results.
The batch passed 48 grouped assertions and three runtime assertions in 31.101 seconds.
It checked native cold convergence, finite gap, exact scalar bits, nonempty iteration rows,
and agreement of default, opt-in and pinned original functions.
See [the cold confirmation](cold-confirmation-v1/RESULTS.md).
The preferred complete artifact is now
[the seven-file patch](cold-confirmation-v1/scalar-cache-with-cold.patch).
Both bounded batches ran once. No physical Nb run or new speed measurement was added.

The staged whitespace check reports warnings in retained upstream source, raw logs,
unified-patch context, and two frozen runner lines. These bytes were not normalized
after qualification. See final-checks/WHITESPACE.json. This is not a clean whitespace pass.
