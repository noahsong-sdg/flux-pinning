# Relocated Nb workflow result

Status date: 21 November 2026. Root and independent saved-file checks passed.
Read [the independent review](RESULT_REVIEW.md). No new run is authorized by this report.

## Result

The relocated code repeated the known Nb operational bracket:
**15.4375–15.53125 K**. Its width is 0.09375 K.
Both routines returned the same retained scalar bits, iteration counts,
and printed iteration-row hashes at all nine temperatures.
These records also match the earlier saved reference exactly.
The full nonlinear state vectors were not saved.
A separate qualification passed all 144 kernel-vector comparisons bitwise.

The checked interface and direct saved reader give the same decisions:

| Selected temperature | Decision |
| --- | --- |
| 12 K | Full bracket above the selected temperature |
| 15.5 K | Unresolved; the bracket crosses the selected temperature |
| 16 K | Full bracket below the selected temperature |

The decision printed by `tc.py run` also equals a separate `tc.py assess` result.
The direct comparison uses the same physical run, not a second workflow trial.
Read [the cross-check](CROSSCHECK.json) and [the decision record](RUN_DECISION.json).

## Scope and fixed model

This is one known task on the same Apple M5 Mac with 32 GiB of memory.
Python is 3.13.11 for the standard-library controller. Julia is 1.10.10.
Julia and BLAS each use one thread. Compiled Julia modules are disabled.
No new package installation, DFT, DFPT, or experimental measurement was done.

The pinned source is IsoME 2.0.0, commit
`9a203166ac1f65973545c58b10f42a86d5cd46ad`.
The model is isotropic, with a constant electronic density of states.
It uses the released, unscaled Nb electron–phonon spectrum and assumed bare mu 0.3.
The electronic scale is 10000 meV. The Coulomb cutoff is 9000 meV.
Native conversion gives mu_ME 0.2908080928150608.
The native mixing schedule and spectrum processing stay unchanged.

Every temperature point starts from a fresh native BCS state.
The operational gap threshold is 0.01 meV. The relative iteration setting is 1e-5.
The cap is 100000 iterations. Minimum iterations are 15.
The Coulomb ramp uses ten iterations. Each arm uses two endpoints and seven bisections.
The final point needs 80134 iterations in both arms, as in the saved reference.
The hot-state NaN is an explicit native sentinel. The reader requires the matching
termination message and bit pattern; it does not accept an arbitrary failed solve.

These controls repeat the frozen finite-model task.
The interval is not experimental uncertainty or a physically validated Nb temperature.
The original and cached routines share the same model and solver assumptions.
They are not independent theories.

## Portability evidence

The builder copied 40 pinned files with 493901 total payload bytes.
The copied interface validated without a scientific source edit.
The source bundle is `/Users/noahs/omega/nb-portable-check-v1`.
The result directory is `/Users/noahs/omega/nb-portable-results-v1`.
Fresh receipts name the relocated entry points and the copied dependency store.
The driver checks its loaded vendor path. Final exact-file verification passed.
The package has no added bytecode files or generated results.

The dependency store is a filesystem copy of an existing installation.
Its initial inventory contains 20601 files and 491836716 logical bytes.
The source and copy matched before use. Preparation took 10.241 seconds.
This is dependency reuse, not a clean installation or a second-host test.
Julia can write usage metadata in the copied store after that initial check.
The initial whole-store hash is not a claim that it stayed unchanged during use.

Static path checks and runtime receipts support relocation.
The old checkout was not denied by an operating-system filesystem policy.
Historical provenance strings still point to some unbundled old files.
They record history; the solver does not use them.
Input redistribution rights remain unverified. This package stays private.

## Cost and resources

| Phase | Wall time | Peak sampled descendant RSS |
| --- | ---: | ---: |
| Fresh qualification | 52.143 s | 2.124 GiB |
| Original arm | 445.378 s | 2.064 GiB |
| Cached arm | 101.895 s | 2.384 GiB |
| Complete paired command | 547.502 s | 2.429 GiB |

The two numerical phase clocks total 599.645 seconds.
This excludes packaging and the pause for independent qualification review.
It is not a full user-task completion-time measurement.
The phase clocks include numerical command startup, preflight, execution,
monitoring, graceful cleanup, and source checks.
Small supervisor helper imports and final receipt writes are outside those clocks.
Each complete numerical command stayed within its registered bound.

The original-to-cached wall-time ratio is 4.37 in this one fixed-order pair.
This is an observed case result, not a general speed claim.
The original arm ran first. Focused tests ran during its startup.
Normal user applications remained open. There was no controlled idle-host trial.
RSS is sampled process memory, not a continuous peak or system-wide pressure measure.
All memory monitors returned samples with no errors. Memory remained advisory.
The cached weights avoid repeated index work and temporary array allocation.
They require more retained memory. The gap-dependent calculation still runs each iteration.

Qualification stayed below 180 seconds. The pair stayed below 2400 seconds.
The original 1200-second arm and 420-second point bounds stayed unchanged.
The output stayed below 64 MiB, and the free-disk reserve stayed above 1 GiB.
No retry, criterion change, or manual action inside either run was needed.
No application was closed or stopped by this test.
No failed result or prior input was removed.

## Saved evidence and checks

The lossless [saved-output archive](saved-output.tar.gz) contains 102 files.
It holds 19510785 raw bytes in a 972632-byte archive.
Every archived member was checked against the retained original.
[SAVED_OUTPUT.json](SAVED_OUTPUT.json) records all sizes and hashes.
The external original files remain intact.

[README.md](README.md) gives the exact commands.
The archive contains the actual command, PID, source, resource, and return-code receipts.
The original reader requires matching entry-point paths. Do not rewrite saved paths
or treat old receipts as a fresh qualification on another host.
A new location requires a new qualification and a new run.

Final checks:

- `python3 -E -B -S -m unittest discover -v`: 12 tests passed in this directory.
- The same command: 14 tests passed in `../current-scalar-v1`.
- The same command: seven tests passed in `../decision-contract-v1`.
- The external bundle verifier and copied input validator passed.
- The external saved reader accepted the fresh qualification and the paired result.
- The tracked-HEAD package build passed in an isolated temporary directory.
- `mypy src` still fails on the existing unrelated `metadata` annotation at
  `src/flux_pinning/environment.py:17`. No full-repository pass is claimed.

Exact commands, logs, and return codes are in [final-checks](final-checks/CHECKS.json)
and [the focused-test record](final-checks/TESTS.json).
The existing dirty user files were not changed by the package checks.

## What to do next

This closes the same-Mac relocation gate after independent final review.
It does not close the second-host, redistribution, or user-benefit gates.
The next useful software step is a small upstream-ready cache change with its tests.
A public tutorial needs a lawfully distributable input and a fresh second-host check.
A claim that the interface helps agents needs a separate same-task comparison.
Do not add material cases merely to increase the count.
The six-material native programme and unfinished Al checkpoints stay paused and preserved.

Writing note: this report follows Simplified Technical English principles.
Full ASD-STE100 dictionary compliance has not been certified.
