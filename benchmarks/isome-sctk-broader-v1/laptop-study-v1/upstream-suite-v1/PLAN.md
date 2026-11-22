# Released-suite compatibility gate

Register this plan and source hashes before Julia execution.
Preserve old studies, failed files, physical criteria and all unique results.

Use IsoME commit 9a203166ac1f65973545c58b10f42a86d5cd46ad.
Run its byte-exact test/runtests.jl through ordinary Julia include.
Do not wrap solvers, rewrite its AST, substitute inputs or install packages.
The patched arm uses the same released test file, without our appended generated tests.
Those generated hot/cold tests already have separate evidence.

The six active released cases are, in order:

| Case | Mode | Required native bracket (K) |
| --- | --- | --- |
| 1 | Imaginary axis, constant DOS, scalar Coulomb | 9–10 |
| 2 | Imaginary axis, variable DOS, fixed chemical potential | 7–8 |
| 3 | Imaginary axis, variable DOS, updated chemical potential | 7–8 |
| 6 | Imaginary axis, variable DOS, matrix Coulomb, updated chemical potential | 7–8 |
| 7 | Real axis, constant DOS, scalar Coulomb | 9–10 |
| 9 | Real axis, variable DOS, updated chemical potential | 7–8 |

The other cases are commented out. Do not claim their coverage.
Keep all three public Nb files, ind_smear15, typEl10000 and native defaults.
These include cutoff7000meV, maximum5000iterations, relative setting1e-4,
minimum gap0.1meV, minimum10iterations and Tc_tol1K.
The parser derives Coulomb terms from the DOS and W files.
Do not replace this with the previous explicit mu0.3/9000meV/nine-point task.

First run the unmodified released baseline. Require all six native assertions to pass.
Obtain independent saved-output review before the patched-default arm.
Stop on baseline failure, timeout, incomplete output or a native numerical-failure marker.
Do not retry automatically, relax a criterion or run the patched arm after that stop.
Only then run the same suite with the reviewed integrated source and default cache off.
Each arm uses its own copied vendor tree and its own output folder.

Require source pins before and after each run, zero exit, accepted supervisor receipt,
matching module/driver/test hashes and PID, one Julia/BLAS thread, and six passed tests.
Record full console output and exact hashes of printed numeric iteration rows.
Require the two row streams to match, in addition to the native bracket assertions.
Exclude banners, file paths and runtime text from this exact row comparison.
Keep suite assertion compatibility separate from native numerical health.
Searches can treat unconverged probes as NaN; the reader must report that evidence.
Native max-iteration, NaN-state, failed-search or ERROR markers block a clean result.
No wrapper records each mutable parsed argument object in this direct suite replay.
Pinned constructors, source flow and full native console are the context evidence.
Do not claim full nonlinear vector equality, experimental accuracy or physical normalization.

Use Julia1.10.10 and the existing copied depot, offline, with compiled modules disabled.
Use the already reviewed whole-phase supervisor. Preserve its cancellation and cleanup logic.
Each arm has an1800-second sleep-inclusive cap with cleanup reserve inside that cap.
There are at most two supervised batches, each below55minutes, total at most3600seconds.
No scalar per-point capacity claim applies to the unmeasured variable-DOS/real-axis work.
Measure sampled descendant RSS; memory stays advisory, including monitor errors.
Keep total study bytes below64MiB and free disk at least1GiB during execution.
Do not close Obsidian or other apps. Do not interrupt other research jobs.

Pass offline reader tests and source checks, then get independent plan review before launch.
A timeout is a censored capacity result, not a failed physical prediction or patch regression.
Retain reached and unreached coverage separately. No new model, author data request,
publication, issue, PR, dependency install or second host is included.
