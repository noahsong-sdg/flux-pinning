# Independent fresh-depot installation result

PASS for dependency installation and IsoME loading into a fresh depot on the existing host and Julia runtime. No new installation, simulation, or Julia process was run by this reviewer.

## Saved evidence checked

The saved result reports accepted true and exit code 0. Its embedded load record exactly matches `LOAD.toml`. All **37 copied source/environment file hashes** match both the recorded pins and the original reference package. The runner and installer hashes match the reviewed source. The relative vendor path remains intact.

The recorded command disables startup/history files and compiled modules. The saved environment selects exactly the new `install-001/depot`, uses `@:@stdlib`, disables automatic precompilation, and selects one Julia and BLAS thread. The load record confirms those paths and thread counts, Julia **1.10.10**, and the copied IsoME source path. The source checks the depot is empty before instantiation; successful completion therefore supports the fresh-depot claim. It does not prove an independently clean host.

The manifest contains **251 dependency entries**, matching the runtime dependency count. The reviewed Julia entrypoint requires every dependency source directory to exist after instantiation. This assertion succeeded. The package count includes standard libraries; it is not a claim that 251 external packages were downloaded. The saved log records package installation. Neither this directory check nor package loading independently exercises every optional lazy artifact.

## Costs and controls

| Measure | Observed value |
| --- | ---: |
| Complete controller elapsed | 91.676022542 s |
| Pkg installation phase | 24.484519667 s |
| IsoME load phase | 65.381204291 s |
| Logical output before receipt | 749325556 bytes |
| Peak sampled descendant RSS | 1770733568 bytes |
| RSS samples | 335 |
| Child high-water, raw Darwin bytes | 1769422848 |

The two Julia phase times total 89.865723958 seconds. They are components of the complete elapsed time, not additional charges. The total also includes copying, process startup, and controller work. Installation and load both fit the 900-second checked budget. Logical output is below 2 GiB. The current free-space snapshot was 14494281728 bytes, above the 2 GiB reserve. The controller polled this reserve during execution, but the receipt does not retain a minimum-free history. These remain polled thresholds, not hard quotas.

Memory was advisory. All 335 samples were available, with no recorded errors. Sampled descendant RSS and individual-child high-water have different scopes and need not agree. This run does not establish a general laptop memory requirement.

Cleanup reports the qualified Darwin outcome `permission_denied_but_no_live_group_members`, meaning its process-group census found no live member. A fresh independent `ps` check found no process with saved PID **28021**. The reviewed cleanup retained the unreaped leader until group cleanup and reap.

## Scope

This closes the fresh-dependency-depot installation/load gap for the pinned **IsoME 1.0.4** package on this host. The Julia executable and system libraries are reused. Compiled modules were disabled. It is not a clean-runtime installation, a second-machine test, a complete optional-feature test, or a current-upstream 2.0.0 qualification. No physical bracket was rerun or accepted by this installation check.

The earlier independent preflight included three passing offline tests and a harmless actual cancellation/failed-receipt exercise. This saved-result review checked the actual output and hashes; it did not rerun the separately reported 47-test suite or build/typecheck. Those repository checks need their own recorded status, including any known limitation.

## Evidence identities

- [Controller result](install-001/RESULT.json): `50fcac59c5575f2897df2bf0c5d0cd3743d32e4dab8c3f10dd9e88e247ce6cef`.
- [Loaded-runtime record](install-001/LOAD.toml): `6990117aa5a51871dbe44661d85e9d0e2a6e15f1a4a9a6880253a5efe12ec9ef`.
- [Installation log](install-001/install.log): `75ee3792b2093f31b1250e5f1801fd05381d568ebe4dec1c9b638eddcb012a36`.
- [Independent preflight](INSTALL_PREFLIGHT_REVIEW.md).
