# Portable scalar Nb reference: execution contract

Registered before the new material calculation, 21 November 2026.

## Question

Can the pinned physical IsoME Nb comparison run from a movable source package?
This is a reproduction test, not a new interaction experiment.
It does not establish general laptop compatibility.

## Frozen physics and acceptance

Copy the released code and existing qualified worker without changing their equations.
Use IsoME commit 21bf3e225bae36d993979e95f0a6ebdb95c0f53a and Julia 1.10.10.
Use the existing projected Nb spectrum in meV without amplitude rescaling.
Use constant DOS, bare mu 0.30, and electronic scale 10,000 meV.
Use the consistently converted 9,000 meV cutoff.
Retain minGap 0.01 meV, conv_thr 1e-5, and the qualified 100,000 iteration allowance.
The parser first receives 5,000 iterations; the saved adapter changes only that allowance.
Use one Julia thread and one BLAS thread.

Repeat the original independent-start bisection sequence.
Start at 4 K and 16 K, then bisect cold/hot bounds until the interval is at most 0.1 K.
Never reuse the preceding temperature's superconducting state.
The expected accepted bracket is 15.53125–15.625 K.
A different classification or failed solve is a failed reproduction, not a revised target.

Require finite Z, correct identity and arguments, and the original termination semantics.
A solver warning or iteration-cap termination invalidates the point.
Threshold termination uses its documented NaN gap sentinel, not a numerical-failure score.
Check every parsed physical parameter against the saved qualified reference.
Use relative tolerance 1e-11 and absolute tolerance 1e-12 for those summaries.
These checks reproduce the existing independent reader's tolerances.
A separate standard-library reader must reconstruct classifications and the bracket.

## Bounds and evidence

Allow one supervised batch, at most 2,400 seconds of checked build/run time.
Allow at most 420 seconds per temperature point and at most nine points.
Use the reviewed owned-process supervisor.
Its cleanup and receipt tails have separate bounds; it is not a filesystem quota or OS deadline.
Stop at its polled output threshold below 64 MiB, with receipt space reserved.
Measure total wall time, child CPU time, sampled group RSS, and individual child high-water RSS.
Memory warnings remain advisory under the approved policy.
A missing RSS sample is unavailable data, not zero memory use.
Record source hashes, dependencies, platform, and all failures.
Retain results even when a solve or verification fails.

Use existing installed dependencies for this first native qualification.
Record that dependency installation is excluded from solver timing.
The subsequent separate-machine gate must measure setup and downloads.
Do not run dependency installation during the timed solver batch.

Before execution, pass corruption, stale-output, classification, and bracket tests.
Obtain an independent implementation review.
After execution, obtain independent saved-output review.
No D4, Al, or six-material continuation is authorized by this small reference runner.

## Native runtime clarification

This reproduces the original operational nonlinear gap-threshold bracket.
It does not reproduce the later continuous eigenvalue certificate.
Use Mach continuous time on macOS or CLOCK_BOOTTIME on Linux.
Bind that clock explicitly into the reviewed process helper.
The deadline includes system sleep; process-suspension testing does not prove actual sleep/resume coverage.
The first qualification shares the host's installed package depot.
It is a relocation test, not a clean-machine dependency test.
