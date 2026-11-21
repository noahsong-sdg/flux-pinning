# Independent laptop-study readiness

Read-only audit: 21 November 2026. No numerical job, build, test suite, restoration, deletion or state mutation ran. This report does not authorize a launch.

## Verified scientific scope

The [original Nb comparison](../../../native-macos-v1/continuation-v1/NB_COMPARISON_CLOSEOUT.md) is complete at its registered resolution. SCTK A has a Tc bracket of 8.05–8.1125 K, including independent-start, nx120 and nmf12 controls. The scalar IsoME mu=0.30 cases at consistently converted 7000/9000 meV cutoffs both give 15.53125–15.625 K. These compare different interaction models. Their difference does not identify a physical cause or reproduce upstream DFT/DFPT.

The [frozen four-arm protocol](../PREREGISTRATION.md) remains incomplete. A includes spin fluctuations and Coulomb electronic Z; B omits spin fluctuations; C omits Coulomb electronic Z; D omits both. Phonon pairing and renormalization remain in every arm. B/C have no completed native Tc brackets in the evidence inspected. Their algebraic input transforms are not solved endpoints.

[D20](</Users/noahs/omega/sctk-panel-reader-v1/Nb-D20-v2/PAIRED_POINT_20K_INDEPENDENT_CLOSEOUT_001.md>) is an accepted hot point: cold/informed eta 0.907399954587/0.907399954592, fresh residuals 9.51e-11/4.16e-11. D4 is unfinished. Neither an unaccepted D4 estimate nor the old nmf12 D8.1125 case supplies its matched baseline bracket.

## Current D4 continuation

The working state is [STATE_MEMORY_ADVISORY_0011.json](</Users/noahs/omega/sctk-panel-reader-v1/Nb-D4-v1/result/STATE_MEMORY_ADVISORY_0011.json>). It is READY, with no current failure. It binds D, 4 K, Q=0, kernel2, nx100/nmf10/ne50, its own initialization/Z and context `eb07b20b…`. It contains five cold apply checkpoints plus one rotation and four informed apply checkpoints. Both starts remain active and unaccepted.

The latest saved checks give cold eta 1.753012914997, full residual 4.5804e-5; informed eta 1.753027874796, full residual 4.3509e-5. Both stability checks are false; represented higher positive modes still block acceptance. Full-space residuals fail 1e-10. Small reduced defects and close eta values do not establish convergence.

I rehashed all eight evidence references in [the last batch closeout](</Users/noahs/omega/sctk-panel-reader-v1/Nb-D4-v1/BATCH_20261118_0016_0017_CLOSED.json>): both RESULTs, complete HOSTs, independent reviews and engineering completions match. Those saved independent reviews checked projection, reduced eigenpairs, full-space reconstruction, phase/frontier and six uncached sums. I did not rerun their large-array audits.

The current [memory activation 004](</Users/noahs/omega/sctk-panel-reader-v1/memory-advisory-v1/ADOPTION_EXECUTION_PLAN_REVIEWED_004.json>) is advisory-only. RSS/pressure/headroom warnings do not censor a result. Deadline, physical disk, owned-process cleanup and scientific gates remain enforced. Earlier failed receipts and recovery branches remain preserved. The original STATE.json and LEDGER.json are historical failed branches; they are not the continuation authority.

## Finite budget and immediate blocker

The last complete HOST charges **9,930 s**. The inner ledger says 9,929 and scientific state says 9,926; use complete-HOST scope, not the lower values. The [D4 budget](</Users/noahs/omega/sctk-panel-reader-v1/Nb-D4-v1/BUDGET.json>) allocates 43,200 s: 39,600 scientific HOST seconds plus one 3,600-second engineering pool. Engineering reservations total 2,100 s, leaving 1,500 s in that pool. With the full pool reserved, 29,670 scientific seconds remain. D20 contributes 36,643 once: combined reserved debit is 50,173 against 79,843. This allowance is scoped to D20+D4, not all four arms or all historical work. No old Al balance transfers automatically.

Next registered action is informed apply8, basis32→40, in a new supervised batch. Current own-Z, initialization, latest informed basis/frontier and cold restart bundle all exist. All 20 declared dependency-role paths exist. At this audit, no tc-material or D4 supervisor process was listed; physical free space was approximately 12.14 GB. These observations are not fresh launch admission or a full runtime hash proof.

**Native continuation is blocked by retired public inputs.** Existence checking 5,428 original dependency pins found 26 missing pwscf.vel files. The [retirement handoff](</Users/noahs/omega/sctk-panel-reader-v1/serial-inputs-v1/RETIREMENT_HANDOFF_REVIEWED_20261118_0017.json>) explicitly forbids further Nb use until exact restoration of all 58 files plus original qualification. Historical full-body checks and later HEAD probes do not guarantee current remote bytes. Use [the reviewed restore manifest](</Users/noahs/omega/sctk-panel-reader-v1/serial-inputs-v1/LEGACY_NB_RESTORE_REVIEWED_002.json>), all 58 manifest paths are currently absent (1,452,686,099 declared bytes). Verify every size/SHA and reserve actual restoration/qualification costs inside the existing pool before admission. No downloads were attempted here.

## Smallest credible Nb attribution path

1. Preserve completed A and D20. Restore/qualify exact Nb inputs and resume the existing D4 state; do not restart either solved prefix.
2. Require the unchanged candidate, stability, higher-mode, fresh-action, uncached-sum and cross-start gates. Censor if time, engineering, disk or registered stage limits run out. A 4/20 K pair, if accepted, is only a broad D bracket and still requires the frozen temperature search and controls.
3. Build only the missing B/C point schedules and matched D search/control packets. Every arm/temperature needs its own Z/context. Seal finite resource allocations before those runs; the remaining D4 budget is not a four-arm completion budget.
4. Report B−A, D−C, C−A, D−B and (D−C)−(B−A) with interval arithmetic. Missing arms leave their contrasts unresolved. Do not fit interactions to the IsoME discrepancy or experimental Tc.

## Minimal honest portable artifact

Package a small, relocatable source-and-evidence bundle with three explicitly separate entry points:

- **Exact operator demonstration:** include [memory-kernel-v1](../../isome-sctk-v1/memory-kernel-v1/README.md), its frozen fixtures, independent review, pinned compiler/build recipe and expected results. Optionally include [the parallel synthetic qualification](</Users/noahs/omega/sctk-panel-reader-v1/cohort-parallel-kernel-v1/RESULTS.md>): serial/1/2/4 workers share the exact 1,212,928-byte payload SHA `1b411d1d…`. Neither is a physical Nb simulation or a Tc reproduction.
- **Saved-result inspection:** include the original Nb comparison, compact independent certificates, model/input conventions and a path-independent viewer/interval-contrast table. Label pending B/C/D contrasts unresolved. Large raw arrays can be an optional checksum-verified evidence download, not an implicit bundled dependency.
- **Optional scalar IsoME reproduction:** include the pinned Nb spectrum, exact mu/cutoff conversion, Julia project/manifest and independent saved-data reader. Retain the model labels. The multi-material panel and its structured-action feasibility notes do not establish a qualified low-temperature iterative certifier.

Exclude VM images, machine-specific absolute paths, caches and unfinished controller trees from the minimum bundle. Include source/license provenance and a checksum manifest. A clean-machine build/test remains a packaging gate; this audit has not demonstrated relocation or compatibility on another laptop. Existing physical Nb certification remains stronger evidence than the synthetic fixture, but it is a separate, heavier reproduction tier.
