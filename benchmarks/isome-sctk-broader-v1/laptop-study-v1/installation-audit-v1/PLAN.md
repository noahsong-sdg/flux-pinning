# Clean dependency installation and upstream audit

Date: 21 November 2026.

## Purpose

The saved-data checks passed after relocation.
The solver still used an existing Julia dependency store (depot).
This does not show that a new user can install the dependencies.
Test that missing step without changing the physical model.

## Execution path

The reference environment pins a relative vendor source path and dependency trees.
Julia Pkg must install these trees into a new, empty depot.
An isolated Julia process must then load the pinned IsoME package.
Use only this depot and the standard library on the Julia load path.
Do not reuse the host package cache, compiled modules, or startup file.
Use the existing Julia 1.10.10 executable; downloading a runtime is outside this test.
Keep the original source and manifest unchanged.

## Bounds and acceptance

Allow at most 900 seconds for installation and package loading together.
Allow at most 2 GiB of logical files under the new output directory.
Require 2 GiB of free disk space throughout execution.
These are polled stop thresholds, not disk quotas.
Preserve partial downloads and the failure receipt after a failure.
Memory measurements remain advisory under the current policy.
Reuse the qualified continuous clock, owned-process cleanup, and memory observer.
Run one Julia process with one Julia thread and one BLAS thread.
Disable automatic precompilation and load with compiled modules disabled.
This avoids a parallel precompile job and measures an installation/load test only.

Pass only if installation exits successfully, the package loads from the copied
vendor source, every manifest package is present, and source hashes stay unchanged.
Record installation and load time separately where the log permits it.
This does not pass a second-machine or a clean runtime installation test.
This does not change or remeasure a physical transition bracket.

## Upstream audit

Pin upstream main at 9a203166ac1f65973545c58b10f42a86d5cd46ad.
Retain the selected source files, their hashes, and immutable source URLs.
Trace the scalar Matsubara calculation, iteration loop, and search entry point.
Separate observed source differences from untested numerical equivalence.
Do not transplant the old adapter or claim a current-upstream speedup from source inspection.
Request an independent source and saved-result check before any public claim.
