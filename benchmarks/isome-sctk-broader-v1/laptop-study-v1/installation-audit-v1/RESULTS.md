# Installation and upstream findings

Date: 21 November 2026.

## Fresh dependency store

The pinned IsoME 1.0.4 environment installed and loaded successfully.
The test used an empty Julia depot on this Mac.
It used the existing Julia 1.10.10 executable.
The host depot, startup file, and compiled module caches were excluded.
The load path contained only the active project and the standard library.

| Measurement | Result |
| --- | ---: |
| Complete controller time | 91.676 seconds |
| Pkg installation time | 24.485 seconds |
| Package load time, with compiled modules disabled | 65.381 seconds |
| Manifest package sources checked | 251 |
| Peak sampled descendant RSS | 1.649 GiB |
| Logical files before receipt | 714.6 MiB |
| Memory samples / errors | 335 / 0 |

The two Julia stage timers exclude interpreter startup and controller work.
The complete time includes those costs and the final source check.
It excludes downloading Julia itself.
Do not add these measurements to the earlier solver comparison as a matched result.
This test did not solve the gap equation.

The copied source and environment hashes stayed unchanged.
The loaded module path pointed to the copied pinned vendor source.
The process exited with code zero.
Owned-process cleanup found no live members after exit.
See [the raw receipt](install-001/RESULT.json), [the load record](install-001/LOAD.toml),
and [the package log](install-001/install.log).
The [independent saved-result review](INSTALL_RESULT_REVIEW.md) passed.
It checked all 37 copied file hashes, source identities, isolation, limits, and cleanup.

This passes a fresh-depot installation and load check on this host.
It does not establish a clean runtime installation, another host, or another operating system.
It does not test optional plotting or every lazy binary artifact.

## Current upstream

The inspected upstream commit is `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
Its project version is 2.0.0.
Eight retained files match their immutable Git blob identities exactly.
The independent source review found repeated scalar coupling work in this version.
That work is the target of the local cache.

The review also found parser, console, schema, and default changes.
The existing adapter cannot run this version without a port.
Current upstream also removes an old gap copy and changes table output.
Thus the measured v1 speedup cannot be stated as a v2 speedup.
See [the independent source review](UPSTREAM_REVIEW.md).

## Verification

All 47 focused Python tests passed.
They include three new installation boundary tests.
See [the commands and return codes](TESTS.json).
The independent preflight also exercised real cancellation with a harmless worker.
See [the preflight review](INSTALL_PREFLIGHT_REVIEW.md).

The tracked package build passed.
Typecheck reported the existing missing `metadata` annotation in `environment.py`.
The package checks used committed source `2145688`, to exclude unrelated working changes.
The new installation scripts were tested separately in the working tree.
See [the package check receipt](PACKAGE_CHECKS.json).

## Next test

Port only the scalar cache to a separately pinned current-version adapter.
First check parser outputs and every explicit physical and numerical setting.
Keep the frozen spectrum unscaled.
Keep fresh physical starts, minimum iterations 15, and the same external search.
Test the uniform-grid kernel against the current dense kernel with full output vectors.
Only then run a matched current-version transition bracket and measure cost.
Do not weaken the old loader's source check or overwrite its saved evidence.

This is a software contribution path.
It does not complete the resolved Nb interaction study or the six-material benchmark.
It does not establish experimental accuracy, publication novelty, or a new physical effect.
