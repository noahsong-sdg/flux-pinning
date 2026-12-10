# Useful superconductivity calculations on a laptop

Current status, 24 November 2026: the Nb D-model point at 4 K is complete.
Both registered starts passed the fixed tests. Their eigenvalues agree within
8.38e-12. Their full residuals are below 1e-10. A fresh operator action and the
six direct sums also passed for each start. Independent checks joined all 37
outer records at a full HOST charge of 23,303 seconds.

The accepted 4 K and 20 K points give only a coarse 4–20 K sign bracket.
The refined transition-temperature search and resolution controls remain open.
The full six-material native benchmark is not complete. One of the 14
registered model sets has a completed transition bracket. This count does
not mean that one whole material programme is complete.
Read [the independent point report](nb-attribution-resume-v1/INDEPENDENT_PAIRED_POINT_4K_001.md).

Earlier, the exact public Al inputs were restored and independently checked.
The saved Al 1.6 K point passed read-only qualification in 5.695 seconds.
Root then ran only this Al queue. The notes below describe that continuation.
Al is now paused after outer batch 18. Its reproducible input files have
been retired for the completed handoff to Nb. Its unique results remain.

The native action in Al outer batch 14 passed. Its HOST record confirms
cleanup. The outer batch then failed at the reader's Python-policy check.
Our parent launch command omitted the required bytecode-prefix option.
The failed batch and its full cost remain saved. No science row was committed.

The unchanged saved-data reader passed with the correct Python flags.
It found a full residual of about 3.58e-5. That value does not pass the fixed
1e-10 limit. Offline recovery then committed this saved progress in 3.109
seconds. The independent recovery check passed. No native action was repeated.
The failed outer batch 14 and its full cost remain unchanged. The fixed
600-second recovery charge comes from the existing Al allowance, once.

Outer batch 16 passed its independent check in 3.235 seconds. The FIRST basis
has six columns. Its full residual fell from 3.58e-5 to 1.37e-5. It remains
above the fixed 1e-10 limit. Stability and higher-mode tests still block
acceptance. Its native action took 1,083 seconds. Its saved memory samples
peaked at about 366 MiB. All 3,792 memory samples were available.

Outer batch 17 also passed its independent check, in 3.340 seconds. It rotated
the INDEPENDENT basis from 32 columns to two retained columns. Two frontier
columns remain. The original mandatory-spectrum and full-space transform
checks passed. A rotation does not accept an eigenvalue or a physical endpoint.

Outer batch 18 passed its independent check in 3.414 seconds. The FIRST
basis has eight columns. Its full residual fell to 4.198412e-6. Stability
and a higher mode still block acceptance. No endpoint is accepted.
The native action took 1,221.659 seconds. The HOST interval was 1,224.149
seconds. Sampled group RSS peaked at 244,793,344 bytes. All 4,265 samples
were available. The independent reader checked 2,085,088 identical entries.
The prior 16 science rows and the other start remain unchanged.
Read [the saved-data proof](nb-attribution-resume-v1/AL16_STAGE0018_INDEPENDENT_READBACK_001.json).

The full point charge is now 39,216.196 seconds. The point has 47,183.804
seconds left. Retained failures and the recovery charge remain counted once.
No Al solver is active. Al is paused after the completed material handoff.
The next original action is outer batch 19: INDEPENDENT operator apply.
It has two retained columns and two new columns. Its required write capacity
is 71,120,928 bytes. The immutable baseline and reader are ready. The action
has not run. Fresh input restoration and admission checks must pass first.

The Al-to-Nb input handoff passed independent checks. It removed only the
129 public Al manifest files, a total of 2,190,295,086 bytes. All 3,682
protected result files kept their hashes, identities and complete inventory.
The restore then fetched all 58 frozen Nb files, or 1,452,686,099 bytes.
Each file passed its full SHA check. No Al input remains in the cache.
The producer markers and locks are clean. Failed records remain saved.

Al preparation took 18.891 seconds. Retirement took 7.789 seconds. Nb
restoration took 417.637 seconds. The three independent readbacks each
finished within their 60-second limit. The conservative lifecycle charge
is 1,200 seconds, once. It is inside the approved Nb 12 K allocation of
43,200 seconds and the Nb D programme of 1,296,000 seconds. It is separate
from Al's allowance. The initial 12-hour allowance is included, not added.
Read [the closed lifecycle record](/Users/noahs/omega/sctk-panel-reader-v1/serial-inputs-v1/al-to-nb12-20261123-v1/LIFECYCLE_CLOSED_001.json).

The Nb 12 K adapter passed offline software checks and independent review.
The unchanged payload decoder then passed on the actual 58 public inputs.
It took 17.009 seconds. Its reported process peak RSS was 29,523,968 bytes.
The independent input check passed. It matched the legacy channel and
frequency fingerprints. No rescaling or new normalization rule was added.
These tests establish input identity. They do not prove physical accuracy.
Read [the independent payload check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/INDEPENDENT_ACTUAL_PAYLOAD_001.json).

The separate Nb 12 K initialization process exited successfully. The native
receipt records 30.886 seconds and confirms cleanup. Its sampled group RSS
peaked at 175,095,808 bytes. All 113 memory samples were available. The
wrapper then failed because a working matdyn0 file had changed. It had
incorrectly treated that generated working file as an immutable input.
The native q-point routine rewrites it. The observed differences replace
coordinates near 1e-17 with zero. The public input file remains unchanged.

The saved initialization passed the original structural and Fermi-denominator
checks. The exact-case recovery then passed an independent check. The
failed HOST and closeout records remain unchanged. Their charge is
40.845 seconds. All 14 old files kept their hashes and file identities.
Two new records document recovery and approval. No initialization was repeated.

The fresh 12 K Z calculation passed. Its native run took 411.589 seconds.
Its sampled peak process memory was 179,568,640 bytes. It wrote
25,058,234 bytes. The independent reader checked all source hashes and
the Fermi-weighted normalization. Both random trial blocks also passed.

The first operator application passed. It took 783.119 native seconds.
Sampled process-group RSS peaked at 216,563,712 bytes. The independent
reader checked 1,087,040 identical entries. The full projected-matrix
error was at most 2.665e-14. No physical mode passed selection.
The independent 16-vector operator application also passed. Its HOST
interval was 838.027 seconds. The independent readback passed, with
a projected-matrix error at most 8.882e-15. No physical mode passed
selection. Batch 5 then passed on the first start. Its independent
readback passed. The matching-sign positive mode has eigenvalue
1.162433 and residual 0.028885. It remains unaccepted. The complete
point charge after batch 14 is 13,312.850 seconds. Batches 11 to 14
passed independent checks. The last first and independent operator bases have
48 and 47 columns. Their matching-sign positive modes have eigenvalues
1.156656 and 1.156608, with residuals 0.00001477 and 0.0002672. Both remain
unaccepted. Both selected modes pass the sign and node tests. They
still fail the fixed acceptance checks. Batch 12
completed an independent-start basis rotation. It retained 31 modes
and 16 frontier vectors. The separate rotation check passed. Batch 15
then failed the frozen reduced-eigenproblem check. Its failed charge
raises the total to 14,182.190 seconds. The calculation then stopped.
No endpoint is accepted.
A separate derived view passed the unchanged saved-data consistency
audit in 4.49 seconds. An independent readback passed. All 517 original
files stayed unchanged. The selected physical residual remains
1.425e-6, above the fixed 1e-10 threshold. Physical acceptance does not
follow from this consistency check.

A separate explicit recovery then committed the saved progress. Its
independent readback passed. The original failed native representation
and failed batch remain saved. The setup and adoption add 77.991 seconds
once. The point total before batch 16 was 14,260.181 seconds.
Batch 16 then completed. Its independent saved-data check passed in
4.742 seconds. The independent basis has 63 columns. Its eigenvalue is
1.1566559742. Its full residual is 3.306913e-5, above the fixed 1e-10 limit.
No start or endpoint is accepted. The full point charge is 15,165.513
seconds. Batch 17 then expanded the first-start basis to 64 columns.
Its independent check passed in 4.784 seconds. Its selected eigenvalue
is 1.1566550919. Its full residual is 1.122887e-7, above 1e-10.
No endpoint is accepted. The full point charge is 16,048.246 seconds.
The registered independent-start rotation, batch 18, completed and
passed separate review. It retained two modes and two frontier vectors.
Batch 19 then completed the first-start rotation. Its separate review
passed in 4.733 seconds. Both rotations retained two modes and two
frontier vectors. Neither rotation accepts a physical endpoint.
The point charge before batch 20 was 16,294.278 seconds. Batch 20
completed the independent-start application. Its saved-data reader passed.
Separate review passed in 4.491 seconds. The basis has four columns. Its selected
eigenvalue is 1.1566612590. Its full residual is 1.581559e-5, above 1e-10.
Stability and a higher mode also block acceptance. No endpoint is accepted.
The full outer interval was 806.461 seconds. The full point charge is
17,205.739 seconds. No physics criterion or memory policy changed.
No solver is active. The next action is first-start apply. It needs
45,171,680 output bytes. Read [the independent batch-20 review](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/stage15-recovery-continuation-v1/INDEPENDENT_ACTUAL_STAGE20_REVIEW_001.json). Read [the independent batch-19 check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/stage15-recovery-continuation-v1/INDEPENDENT_ACTUAL_STAGE19_REVIEW_001.json).
Read [the batch-17 review](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/stage15-recovery-continuation-v1/INDEPENDENT_ACTUAL_STAGE17_REVIEW_001.json).
Read [the batch-16 review](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/stage15-recovery-continuation-v1/INDEPENDENT_ACTUAL_STAGE16_REVIEW_001.json).
Read [the independent recovery check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/stage15-recovery-adoption-v1/INDEPENDENT_ACTUAL_ADOPTION_REVIEW_001.json).
Read [the independent batch-11 check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/INDEPENDENT_FIRST_APPLY_005.json).
Read [the independent batch-10 check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/INDEPENDENT_INDEPENDENT_APPLY_004.json). No new endpoint or
refined bracket is accepted.
Read [the independent batch-9 check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/INDEPENDENT_FIRST_APPLY_004.json).
Read [the independent operator check](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/INDEPENDENT_FIRST_APPLY_001.json).
Read [the failure diagnosis](/Users/noahs/omega/sctk-panel-reader-v1/cohort-nb-D-graph-v1/activation-v1/points/0997b7749b9749b3d9bee8f1/ORIGIN_FAILURE_DIAGNOSIS_001.json).

Memory remains advisory. Physical criteria and finite budgets did not change.
Obsidian stays open.

Technical report and article draft. Updated 23 November 2026. Not published.
The text uses Simplified Technical English principles. It is not certified to ASD-STE100.

## The objective

Help a researcher answer this question:

**When is a low-cost isotropic calculation sufficient for a decision?**

The second question is equally important:

**When does omitted interaction information change that decision?**

The first users would be students, researchers, and engineers with public interaction data.
They would not need a computing cluster for every change to a superconductivity model.
This is a narrower objective than material discovery from a chemical formula.

## What calculation should we make faster?

Optimize the time needed for a verified transition temperature, T_c.
Keep the physical inputs, numerical resolution, and acceptance criteria fixed.
Report memory, preparation time, and unsuccessful work with the result.

Use the full temperature search as the main performance test.
Use one full gap-operator action as the smaller development test.
The operator takes a proposed gap shape and calculates its response.
Our iterative solver calls this operation many times.
A faster action is useful only if the complete search also becomes cheaper.

Do not use peak floating-point operations as the main target.
Do not use a small synthetic test to claim a production speed improvement.
Do not compare a cold reference with a warm candidate without charging preparation costs.

The accounting equation is:

    total time = input preparation + Z preparation + all operator actions
                 + solver updates + verification + temperature search

Z is the normal-state renormalization term.
It describes interaction corrections to electron propagation.
Its precise definition depends on the theory and code.

Report two costs when public prepared inputs are available.
One cost starts from those inputs.
The other includes their upstream generation, if that cost is known.
An unknown upstream cost must remain unknown.

## Why this part of the workflow?

Normal-state density functional theory, or DFT, calculates electronic structure.
Density functional perturbation theory, or DFPT, can calculate phonons and electron–phonon coupling.
We consume released outputs from these expensive upstream stages.
We are not currently reproducing those stages.

The downstream superconductivity calculation can reuse these inputs across temperatures and interaction choices.
That reuse makes it a useful laptop target.
It also limits the result to the supplied material structure and interaction model.
It cannot predict arbitrary materials without suitable upstream data.

IsoME solves isotropic Migdal–Eliashberg equations.
The isotropic approximation averages information about electronic momentum.
Its input can include the electron–phonon spectrum, density of states, and a screened Coulomb interaction.
The package already uses sparse frequency sampling.
A new wrapper alone is not a new numerical method.
[Source: IsoME paper](https://arxiv.org/html/2503.03559v2).

Our SCTK-based calculation retains more resolved interaction information.
We adapted its gap operator for bounded memory use.
We use tiles, streamed coefficients, exact reuse, and small blocks of trial vectors.
These techniques avoid storing the complete dense operator.
They do not eliminate the cost of repeated operator actions.

## What the literature already solves

| Work | Relevant result | Consequence for our project |
|---|---|---|
| Wang et al., PRB 102, 134503 (2020) | An intermediate representation compresses the frequency dependence of a linearized gap calculation. | Frequency compression is established work. We must compare with it. |
| Wallerberger et al., SoftwareX 21, 101266 (2023) | The sparse-ir libraries provide compact representations and sparse sampling. | Use an existing library before developing another representation. |
| Mori et al., PRB 110, 064505 (2024) | Compact frequency sampling supports anisotropic calculations for Al, Pb, and Nb, including temperatures below 1 K. | “Low-temperature laptop physics” needs a concrete cost comparison. Low-temperature capability alone is not novel. |
| IsoME, CPC 315, 109720 (2025) | Public isotropic workflows support several input and approximation levels. | Keep IsoME as a useful reference and possible user interface. |
| EPW theory documentation | Its superconductivity implementation describes intermediate representations and sparse sampling. | Compare against mature software, not only our original dense implementation. |

Sources: [Wang](https://arxiv.org/html/2004.08591),
[sparse-ir source release](https://github.com/ElsevierSoftwareX/SOFTX-D-22-00160),
[Mori](https://doi.org/10.1103/PhysRevB.110.064505),
[IsoME](https://arxiv.org/html/2503.03559v2),
[EPW](https://docs.epw-code.org/Theory.html#intermediate-representation-and-sparse-sampling).

Wang et al. compare roughly 150 representation coefficients with thousands of uniform frequency points in a Nb example.
These counts are not a measured speed ratio for our calculation.
The SCTK Coulomb quadrature is also not the gap-frequency grid in Eliashberg theory.
We cannot apply the reported reduction directly to SCTK's nmf parameter.

IsoME version 2 now includes a real-frequency solver.
That solver can address spectra without a separate analytic continuation step.
It is a different target from our pinned imaginary-frequency transition benchmark.
Do not upgrade the frozen study silently.
[Source: author release announcement](https://cheil.github.io/blog/2026/new-release-isome-v2/).

## The most useful development order

1. Release a small reproducibility package with clear input and model labels.
2. Profile a complete accepted temperature point.
3. Separate operator cost from the number of required actions.
4. Test exact operator optimizations against the saved physical action.
5. Test a better iterative method against the unchanged full residual and mode checks.
6. Measure the complete transition search, including failed attempts and controls.

Keep exact optimizations separate from approximations.
Changing cache storage can preserve every pair calculation.
Truncating a physical basis introduces a new numerical approximation.
The second change needs an error study.

Our long Al continuation shows why action count matters.
A candidate can appear stable inside a small basis while its full residual remains too large.
Faster pair arithmetic alone may not solve that problem.
Preconditioning and better subspace selection are candidates for later tests.
They are not implemented or validated improvements in this report.

## A concrete product and a research test

The useful product is a small command-line workflow.
It accepts a named public input set and explicit interaction choices.
It returns a T_c interval, verification status, runtime, and memory measurements.
It reports an unresolved result when the limits expire.
It does not convert failure into a physical prediction.

The useful research test compares this workflow against existing methods at equal numerical accuracy.
The primary result would be a cost-versus-error curve.
A secondary result would identify which interaction choices change a predeclared decision.
The study must include cases where the cheaper method is sufficient.

A possible decision is whether a calculation supports T_c above an operating threshold.
Choose that threshold before inspecting the ablation results.
Use interval bounds to classify supported, excluded, or unresolved cases.
This is a proposed test, not a completed engineering recommendation.
T_c alone does not establish useful current, field tolerance, manufacturability, or cost.

## What was completed now?

The [portable kernel package](portable-kernel/README.md) builds without the retained VM or private BLAS archive.
It uses the operating system's BLAS library.
It contains real pair and operator code with synthetic interaction coefficients.

The relocated macOS test produced identical payloads in all four runs.
The complete build and test sequence took 2.79 seconds.
Maximum individual child memory was 71,499,776 bytes, about 68.2 MiB.
This measurement includes compilation.
It is not the maximum combined memory of all processes.

The package is a qualification tool, not a complete material solver.
Linux is an intended build target but was not tested in this run.
A separate laptop test remains necessary before claiming general portability.

## Continue or stop?

Continue with the small software package and focused Nb attribution.
Pause the expansion of the six-material native campaign.
Preserve its registration, results, and unfinished checkpoints.

Stop a proposed extension if it only repeats an established interaction effect.
Continue if it supplies a verified cost reduction, a reusable numerical test, or a decision-relevant model comparison.
The independent [readiness report](INDEPENDENT_READINESS.md) records the remaining Nb work and its finite budget.

Writing note: this draft uses short sentences and defined technical terms.
Full ASD-STE100 vocabulary compliance has not been certified.


## Released-suite check completed on 22 November 2026

The released IsoME baseline and patched default each passed all six active Nb
tests on this Mac. All 3,470 printed numeric iteration rows matched exactly.
The cache was off in the patched run. This checks compatibility, not speed.
The supervised runs took 395 and 391 seconds. Peak sampled memory was 3.55
and 3.35 GiB. No registered numerical-failure marker or monitor error was found.
The independent baseline review passed before the patched run. The final
paired review and detailed measurements are saved in upstream-suite-v1/.
This does not establish experimental accuracy or second-host portability.
It does not complete the six-material SCTK programme.


## Portable review kit prepared on 22 November 2026

The exact cache patch, upstream license, tested dependency lock and read-only
verifier now form a 35 KB archive. Six verifier regressions passed. A new
source copy accepted the patch and matched all 22 qualified files. Independent
review passed. The extracted archive also passed its read-only checks.
This is local preparation for a second host. It is not a second-host result.
The kit has no material data or installed dependencies. A new installation
will need additional downloads, storage and runtime. Read
review-package-v1/README.md and review-package-v1/RESULTS.md.


## Cache reversal check completed on 22 November 2026

A fresh pair tested the same native Nb task with cached execution first.
Both arms exactly matched all nine saved scalar and printed-row records.
The bracket remains 15.4375–15.53125 K. Independent saved review passed.
The cached calculation took 94.50 seconds. The uncached calculation took
407.44 seconds. The observed ratio was 4.31. This is one local pair.
The earlier uncached-first pair had a ratio of 4.21 on another occasion.
Do not pool these ratios or infer general order independence.

The cache used more memory: 2.485 GiB versus 2.180 GiB sampled peak RSS.
The whole supervised batch took 502.16 seconds. No memory sample failed.
No physical input, tolerance, numerical rule or memory policy changed.
This is evidence of a local cost reduction, not new superconducting physics.
Read [the detailed report](order-check-v1/RESULTS.md) and its independent review.

The study tests and tracked package build pass. The existing package-wide
metadata annotation error remains. A separate typecheck Python lacks an OS
process API used by the supervisor. Its failed test log is retained; the five
supervisor tests pass with the production Python used for the actual run.
No fallback or permission change was needed.

Stop this one-pair study here. A separate-host result and verified input
redistribution rights remain release gates. The full six-material programme
remains paused. No result was submitted or published.


## Input rights and second-host route on 22 November 2026

The qualified Nb spectrum comes from the separate PRL release. Its exact
conversion is verified. No explicit data redistribution license was found in
the bounded primary-source audit. The MIT software license does not settle
that file's rights. The new source-only package excludes the spectrum. A
recipient fetches the public original and must match both frozen hashes.
This avoids our redistribution; it does not establish a missing license.

Local staging, the live download and all unchanged native pins pass. Four
preparation tests, five staged process tests, workflow lint and study typecheck
pass. The tracked package builds; its known metadata typecheck error remains.
Independent rights and code/plan reviews pass. No physics criterion changed.

The user approved one private standard M1 hosted attempt. Setup and fresh
qualification passed. All eight completed points match the reference exactly.
The ninth point follows the exact saved prefix but hit its 420-second cap.
The cached arm did not start. Full second-host validation remains incomplete.
Cleanup passed. No memory policy or physics criterion changed. No retry ran.
Read [the attempt report](rights-portability-v1/REMOTE_ATTEMPT_001.md) and
[the resource-only proposal](rights-portability-v1/RETRY_PROPOSAL_002.md).
The full six-material programme remains paused. Nothing was published.


## Reviewed second-host retry

The separate resource-only revision passes 11 regression tests, four
preparation tests and five production supervisor tests. Source pins, lint,
study and current package type checks, and the isolated package build pass.
An independent reviewer checked the new arm and point reservations. The
sealed package preserves all scientific source and prior evidence. It keeps
the 2,400-second pair cap, 55-minute job cap and memory policy.
No new run has started. Read
[the retry plan](rights-portability-v1/retry-002/PLAN.md).

## Completed separate-host check

The approved retry passed. An independent saved-file review also passed.
All 18 physical points, 144 kernel cases and three parser contexts match
the historical reference. Both arms give [15.4375, 15.53125] K.
The uncached arm took 1,618.48 seconds. The cached arm took 218.46 seconds.
Their observed time ratio is 7.41 for this one ordered pair. It is not a
general speed claim. The cached arm used more sampled resident memory:
1.96 GiB, versus 1.60 GiB uncached. No memory-monitor error was recorded.
Both outer supervisors verified cleanup. Physics and memory criteria stayed
unchanged. Only the reviewed resource time accounting changed.

The separate-host gate now passes for this scalar task. The full six-material
study remains paused. The data redistribution license remains unresolved.
The source-only package excludes the material spectrum. No result was made
public or sent upstream. Read the completed attempt and independent review.

[Completed report](rights-portability-v1/retry-002/REMOTE_ATTEMPT_002.md).


## Private contribution recipe

The verified scalar-Nb runtime now has a compact recipient recipe. It keeps
the original runtime archive exact. Its offline verifier checks package
integrity and states that no new physical calculation has run. Model metadata
and the reference-result record keep the scalar assumptions and cost limits
visible. The verifier and tests work after relocation. The project build and
type checks pass. Read
[the recipient guide](contribution-recipe-v1/release-candidate/README.md) and
[the preparation result](contribution-recipe-v1/RESULTS.md).

No new simulation or public release occurred. Our release license remains
unselected. The data grant remains unresolved, and the spectrum is omitted.
The full six-material programme remains paused.


## Native D4 restart: 23 November 2026

Stage 0022 stopped at the disk admission limit. It produced no new numerical checkpoint.
The failed files and state remain intact. The full host charge is 13,083 seconds.
This differs from the unchanged inner receipt. The larger charge is used for continuation.

A read-only audit found recent incomplete Git packs outside the Nb results.
Two packs contained exact incomplete copies of a retained archive.
Independent streaming checks used less than 76 MB of resident memory.
Exact file and open-handle checks passed before removal.
The cleanup recovered about 3.9 GiB. The source archive remains intact.
Its exact path is now excluded from local Git ingestion.
The initiating app or process is still unknown.

The versioned restart keeps the physical source and all prior records unchanged.
It uses a new working-state path and preserves the failed scientific batch.
Its first-admission pins cover the current checkpoint inputs.
The independent review must also validate the full retirement history.

The approved total stays at 43,200 seconds.
The science allowance is 39,240 seconds. The engineering allowance is 3,960 seconds.
No old reservation is refunded. The final qualification passed 19 tests.
All 5,428 dependency pins passed. Type checks and both package builds passed.
These are engineering results. They do not establish a new physical result.

The independent final review is pending. No restart has begun at this report point.
The memory policy, physical thresholds, deadlines, and disk floor remain unchanged.
Obsidian remains open. The full six-material programme is not complete.

Read [the recovery plan](nb-attribution-resume-v1/CONTINUATION_RECOVERY_PLAN_20261123_002.md).


## Completed bounded D4 retry: stage 0023

The retry passed its execution checks. The independent saved-data review also passed.
The native supervisor took 769.43 seconds.
The full host interval was 780.399 seconds, about 13 minutes.
Peak sampled family memory was 546,357,248 bytes, about 521 MiB.
Cleanup passed. No native solver or active-stage lock remains.
Obsidian remains open. About 4.1 GB of disk space was free at closeout.

The informed basis grew from 48 to 56 vectors.
Its selected eigenvalue is 1.753019845575613.
Its full residual fell from 1.3574464e-7 to 1.0851309e-8, a factor of 12.51.
All six uncached sums passed. The largest absolute difference was 8.67e-19.
The inherited basis bytes, physical context, and failed-attempt history passed their checks.

This point is not accepted.
The residual is still 108.5 times the fixed 1e-10 limit.
The eigenvalue change is 3.56e-8. It exceeds the fixed 1e-8 stability limit.
The two starts differ by 3.12e-6. This also exceeds their fixed 1e-8 limit.
A higher represented mode remains unresolved. No temperature bracket or interaction claim follows.

All 23 outer records and all 21 scientific batches remain preserved.
Batch 20 remains failed. Batch 21 records the successful retry.
The full host charge is now 13,864 seconds.
The inner receipt remains unchanged at 13,853 seconds.
Engineering reservations total 3,840 of 3,960 seconds. No review is pending.
The science allowance stays at 39,240 seconds.
The total stays at 43,200 seconds. No physics criterion changed.

The next registered action is the cold-start apply.
It has not run. The full six-material benchmark remains incomplete.
The pre-dispatch qualification passed 19 tests.
The independent post-run check verified the actual saved output and all 23 host records.
Those checks serve different purposes.

Read [the independent result](nb-attribution-resume-v1/STAGE0023_INDEPENDENT_READBACK.md) and
[the exact closeout](nb-attribution-resume-v1/NATIVE_RESTART_CLOSEOUT_20261123_005.json).


## D4 continuation: stage 0024 checked; stage 0025 started

The cold-start basis grew from 8 to 10 vectors.
The saved frontier specified two vectors. No block size was changed.
Execution and independent saved-output checks passed.
The full host interval was 759.826 seconds.
Peak sampled family memory was 260,177,920 bytes, about 248 MiB.
All six uncached sums matched exactly. Cleanup passed.

The cold-start eigenvalue is 1.7530200979879351.
Its residual fell from 6.4010513e-6 to 1.5129927e-6.
This is a factor of 4.23. It still fails the fixed 1e-10 threshold.
Eigenvalue stability and the higher-mode check also fail.
The two starts differ by 2.52412e-7. Their fixed limit is 1e-8.
No endpoint or temperature bracket is accepted.

The full host charge is 14,624 seconds.
The old inner receipt remains unchanged at 14,612 seconds.
The stage 0024 independent audit was completed once.

Stage 0025 has started. It applies the saved eight-vector informed frontier.
The expected basis change is 56 to 64 vectors.
It uses the same reviewed runtime, physical inputs, and acceptance criteria.
Its final audit uses the last 60 seconds in the current engineering reserve.
No later stage can be admitted under that reserve.
Any later allocation change must keep the approved 43,200-second total.

Obsidian remains open. All prior results and failed files remain preserved.
The full six-material benchmark is not complete.


## D4 stages 0024 and 0025: independent checks complete

Both registered actions passed execution and independent saved-output checks.
The cold basis has 10 vectors. The informed basis has 64 vectors.
The full host intervals total 1,539.719 seconds, about 26 minutes.
Peak sampled family memory was 650,248,192 bytes, about 620 MiB.
All cleanup checks passed. No solver or active-stage lock remains.
Obsidian stays open. About 4.06 GB of disk space remains free.

The informed eigenvalue is 1.7530198472643979.
Its residual fell from 1.0851309e-8 to 8.8376361e-10, a factor of 12.28.
Eigenvalue stability now passes. The change is 1.68878e-9 against the fixed 1e-8 limit.
The residual still exceeds the fixed 1e-10 limit by a factor of 8.84.
A higher represented positive mode remains unresolved.
Its residual is 1.8841442e-9.

The cold eigenvalue is 1.7530200979879351.
Its residual remains 1.5129927e-6 after its independently checked improvement.
The two starts differ by 2.50724e-7. Their fixed limit is 1e-8.
The endpoint is not accepted. No new temperature bracket or interaction claim follows.

The independent readers verified every inherited and incoming basis vector.
They also checked the full retirement history, physical context, source, runtime, and own Z data.
All six uncached rows passed for both actions.
The largest stage 0025 absolute discrepancy was 4.34e-19.
All 25 outer records and 23 scientific batches remain preserved.
The old failed batch remains failed. No failed result became a score.

The full host charge is now 15,404 seconds.
The original inner receipt remains unchanged at 15,402 seconds.
Both independent audits were completed once.
Engineering reservations now total 3,960 of 3,960 seconds. No review is pending.
The next registered arm is cold. Another dispatch is not admitted under the exhausted audit pool.

A proposed accounting change now covers the remaining registered work more directly.
An independent reviewer checked its counts and conservation of the total.
It proposes 6,060 seconds for engineering and 37,140 seconds for science.
Their sum remains the approved 43,200 seconds.
This is a proposal. No new runtime or allocation is active.
The successor must preserve failure boundary 0022 and introduce execution-history cutover 0025.
It must keep the current state and every prior command, adoption, receipt, and result.
It must not invent a new failure to change a spending plan.

No physics code changed in this continuation.
The same reviewed runtime and acceptance tests were used.
The full six-material benchmark remains incomplete.

Read [the stage 0025 review](nb-attribution-resume-v1/STAGE0025_INDEPENDENT_READBACK.md),
[the exact closeout](nb-attribution-resume-v1/NATIVE_RESTART_CLOSEOUT_20261123_006.json), and
[the next accounting proposal](nb-attribution-resume-v1/NEXT_ACCOUNTING_CHANGE_20261123_001.md).

## D4 accounting update after stage 0025

The internal allocation change is now qualified and independently reviewed.
The total allowance stays at 43,200 seconds.
Engineering has 6,060 seconds. Scientific host stages have 37,140 seconds.
All prior reservations remain charged. No reservation was refunded.
The qualification and review reserved 120 seconds before their checks started.
Engineering reservations now total 4,080 seconds. Both checks are complete.

The old supervisor used the failed stage 0022 as its execution boundary.
A budget change after a successful run needs a different boundary.
The new supervisor keeps failure boundary 0022 and adds execution boundary 0025.
In simple terms, a new spending plan does not make a successful run a failure.
All 25 old records keep their original commands and plan identities.
The current state stays in its existing file. Activation did not change its bytes.
This avoids a reset or an overwrite of sealed evidence.

Fifteen regression tests passed. The type check passed for 16 source files.
The package build and whitespace check passed.
The read-only qualification checked the native runtime and source inputs.
It also checked the physical context, saved state, and complete host charge.
The independent reviewer repeated the 15 tests and checked the same evidence.
These checks permit execution. They do not accept a physical endpoint.

The full host charge before the next run is 15,404 seconds.
The next registered action is cold. Its basis will grow from 10 to 12 vectors.
The memory policy stays advisory only. The physical acceptance tests do not change.

## D4 stage 0026: cold action checked

The cold basis grew from 10 to 12 vectors.
The supervised host interval was 747.885 seconds, about 12.5 minutes.
Peak sampled process-family memory was 262,225,920 bytes, about 250 MiB.
The supervisor and diagnostic cleanup checks passed.
No benchmark solver or active-stage lock remains. Obsidian stays open.

The cold eigenvalue is 1.7530198178071765.
Its residual fell from 1.5129927e-6 to 3.7980516e-7, a factor of about 3.98.
This residual remains about 3,798 times above the fixed 1e-10 limit.
Eigenvalue stability does not pass.
A higher positive represented mode remains unresolved.
The two starts differ by 2.94572e-8. Their fixed limit is 1e-8.
The endpoint is not accepted. No new temperature bracket or interaction claim follows.

The independent reader checked all inherited and new basis vectors.
It checked the source, runtime, physical context, saved Z data, and retirement records.
All six uncached rows passed. The largest absolute difference was 8.67e-19.
All 26 outer records and 24 scientific batches remain preserved.
The old failed batch remains failed.
The 15 allocation tests also passed after the new stage changed the live history.
This confirms that their frozen history fixtures remain usable.

A manual host-receipt writer added literal backslash-n bytes at the end of JSON.
Those bytes made the receipt invalid JSON. They did not change its data fields.
The malformed receipt remains preserved under its own file name.
The correction changed only the two trailing bytes to one newline.
An independent byte comparison and JSON check confirmed this narrow change.
No numerical file, state, or timing value changed during this correction.

The complete host charge is now 16,152 seconds.
Engineering reservations total 4,140 of 6,060 seconds. All reserved reviews are complete.
The science allowance remains 37,140 seconds. The total stays at 43,200 seconds.
The next registered arm is informed.
The physical inputs and acceptance tests did not change.
The full six-material benchmark remains incomplete.

Read [the stage 0026 review](nb-attribution-resume-v1/STAGE0026_INDEPENDENT_READBACK.md)
and [the stage 0026 closeout](nb-attribution-resume-v1/NATIVE_RESTART_CLOSEOUT_20261123_007.json).

## D4 stage 0027: registered restart in progress

The informed basis reached its fixed limit of 64 vectors.
The registered method then restarted the search in a smaller basis.
It kept two modes and formed two correction vectors.
The native action now uses these four vectors.
The original 64-vector checkpoint remains preserved.

This operation does not start the physical calculation from zero.
Each retained vector is a linear combination of the previous basis vectors.
The same transformation applies to their saved operator images.
Correction vectors span the residual directions that remain after this compression.
This lets the search continue without an ever larger working basis.
It does not by itself prove that the result is accurate.

The independent output check will compare the transformation with the saved parent.
It will also test orthogonality and the correction subspace.
The physical residual, phase, higher-mode, and two-start tests still apply.
The reader must reset its stability history after a restart.
It cannot claim stability from the preceding uncompressed basis alone.
No endpoint is accepted while this action is in progress.

## D4 stage 0027: restart and informed action checked

The supervised action passed. Its complete host interval was 753.929 seconds.
The independent saved-data review also passed.
The restart reduced the informed basis from 64 vectors to two retained vectors.
It then added two correction vectors. The new checkpoint has four vectors.
The original 64-vector checkpoint remains preserved.

The independent reader checked both transformed basis arrays against the parent.
The arrays matched the recorded transformation exactly.
The joint orthogonality error was about 1.20e-14.
The residual-subspace reconstruction error was about 4.16e-14.
Both pass the existing 1e-10 limits for these checks.
All six uncached rows passed. The largest absolute difference was 4.34e-19.
The reader also checked every prior stage, source, context, and saved Z input.

The informed eigenvalue is 1.7530198472365213.
Its residual is 1.7525389e-10, about five times lower than before this action.
It remains about 1.75 times above the fixed 1e-10 limit.
Stability is not accepted: its history must restart after basis compression.
The higher positive mode remains unresolved at a residual of 2.5788508e-10.
The two starts still differ by about 2.94e-8, above their 1e-8 limit.
The endpoint is not accepted. No new temperature bracket follows.

Peak sampled process-family memory was 991,084,544 bytes, about 945 MiB.
This includes the restart stage. It is larger than the native process alone.
The complete host charge is now 16,906 seconds.
Engineering reservations total 4,200 seconds. The stage review is complete.
The next registered action is cold. It will grow from 12 to 14 vectors.
The physical criteria and total allowance did not change.

Read [the independent stage 0027 review](nb-attribution-resume-v1/STAGE0027_INDEPENDENT_READBACK.md).

## D4 stage 0028: cold action checked

The cold basis grew from 12 to 14 vectors.
The supervised host interval was 755.479 seconds.
The independent saved-output review passed.
It checked inherited and new vectors, retirement records, and all 28 outer stages.
It also checked the source, runtime, context, saved Z data, phase, and frontier.
All six uncached rows passed. Their largest absolute difference was 8.67e-19.
The informed arm did not change during this action.

The cold eigenvalue is 1.7530198309873601.
Its residual fell from 3.7980516e-7 to 8.5203909e-8, a factor of about 4.46.
The residual remains about 852 times above the fixed 1e-10 limit.
Its eigenvalue change is 1.31802e-8, above the fixed 1e-8 stability limit.
The higher represented positive mode remains unresolved at residual 5.0019229e-9.
The two starts now differ by 1.6249161e-8, above the fixed 1e-8 limit.
Neither start has an accepted endpoint. No new temperature bracket follows.

The two actions in this continuation used 1,509.408 host seconds, about 25 minutes.
The largest sampled process-family memory was about 945 MiB during the restart action.
The cold action peaked at 333,332,480 bytes, about 318 MiB.
These observations do not establish a speed or peak-memory improvement from restarting.
They show that these two registered actions fit on this laptop under its current load.

The full host charge is now 17,662 seconds.
The original inner receipt stays unchanged at 17,661 seconds.
The difference is the measured whole-host interval. No earlier charge was reset.
Engineering reservations total 4,260 of 6,060 seconds. Both stage reviews are complete.
The science allowance stays at 37,140 seconds. Its remaining allowance is 19,478 seconds.
The total allowance stays at 43,200 seconds.
All unique results, failed evidence, and frozen inputs remain preserved.
No physics source or acceptance criterion changed during this continuation.

The next registered arm is informed.
No benchmark solver or active-stage lock remains. Obsidian stays open.
The full six-material benchmark remains incomplete.

Read [the independent stage 0028 review](nb-attribution-resume-v1/STAGE0028_INDEPENDENT_READBACK.md)
and [the paired closeout](nb-attribution-resume-v1/NATIVE_RESTART_CLOSEOUT_20261123_008.json).

The final saved-history test run passed all 15 regression tests in 0.273 seconds.
The independent check confirmed that failed scientific batch 20 remains failed.
All 26 scientific batches and 28 outer receipts remain accounted for.
The final source-seal and complete host-ledger replay passed.
The final whitespace check passed. About 3.97 GB of disk space remains free.
No production or physical source changed, so no new package build was needed in this continuation.

## Full native scope audit and D4 stage 0029

The full benchmark requires 14 native bracket and control sets across six materials.
Only Nb A has a complete qualified set in the current saved evidence.
Accepted Al temperature points do not constitute its complete A or D bracket.
The saved 36 scalar terminal cases also do not constitute the native benchmark.
Read [the full remaining-work audit](../FULL_BENCHMARK_REMAINING_20261123_001.md)
and [the executable requirements](../FULL_NATIVE_EXECUTION_REQUIREMENTS_20261123_001.md).

Stage 0029 expanded the informed basis from four to six vectors.
The complete host interval was 777.517 seconds.
The independent saved-output review passed, including all six uncached rows.
The informed eigenvalue is 1.753019847333849.
Its residual is 5.9244149e-11. Stability passes. No higher-mode blocker remains.
This is an accepted candidate under the per-start reader rules.
It is not yet a qualified start: fresh and oracle checks remain required.
The cold start is also unfinished. No paired endpoint or new temperature bracket follows.

The complete host charge is 18,440 seconds.
The inner receipt stays unchanged at 18,439 seconds.
All 29 outer receipts and 27 scientific batches remain preserved.
The frozen scheduler selects a cold apply next.
The total, physical inputs, and acceptance tests remain unchanged.

The actual next Al point is 1.6 K. Its own initialization and Z evidence is retained.
Its 129 pinned public input files must be restored before continuation.
Their total size is 2,190,295,086 bytes.
The existing restore runner is Nb-only. A new bounded Al adapter needs qualification.
No Al download or second scientific calculation was launched during this audit.

## Nb D at 4 K: independent checks through stage 0031

Stage 0030 expanded the cold basis from 14 to 16 vectors.
Its eigenvalue is 1.7530198456322355. Its residual is 1.4640185e-8.
The two eigenvalues agree within 1e-8. The cold residual and stability still fail.
A higher mode also remains unresolved. This point is not accepted.

Stage 0031 evaluated the informed candidate with a fresh operator image.
The residual is 5.9244114e-11. The fixed limit is 1e-10.
The image difference is 3.1052e-16. Its allowed bound is 2.2009e-13.
The independent reader verified the full vector and the conventional channel.
All six uncached sums, source pins, history, and cleanup checks passed.
The informed start still needs its final oracle check.

The complete host charge is 19,983 seconds. Earlier charges stay unchanged.
Engineering reservations total 4,440 of 6,060 seconds. All 31 reviews are complete.
The science allowance stays at 37,140 seconds. The total stays at 43,200 seconds.
Stage 0032 now runs the next registered cold apply, from 16 to 18 vectors.
No physical input or acceptance criterion changed. All results remain preserved.

The Al restore adapter passed its offline tests and independent review.
It has not restored inputs or resumed Al physics.
The cache transition must follow a checked, stopped Nb calculation.
The full benchmark still has one complete native bracket and control set out of 14.

Read [the stage 0031 review](nb-attribution-resume-v1/STAGE0031_INDEPENDENT_READBACK.md).

## Nb stage 0033 and material dispatch preparation

The informed start passed its final oracle check and independent review.
The six final uncached sums pass. Its fresh image and phase checks also pass.
The cold start still has a residual of 2.2282766e-9, above the 1e-10 limit.
Stage 0034 now expands the cold basis from 18 to 20 vectors.
The paired endpoint is not accepted. The full benchmark remains incomplete.
The complete host charge through stage 0033 is 20,898 seconds.
Engineering reservations total 4,560 seconds. No charge was removed.

The first oracle audit failed because Python tuples differ from saved JSON lists.
Their scalar values were identical. The corrected reader compares JSON arrays.
A changed scalar still fails. The original failed script and evidence remain saved.
No solver, result, or physics criterion changed.

The new material dispatcher reuses the existing solver and search graph.
The earlier graph wrapper fixed the material and grid to Al.
The new wrapper reads each material grid from its pinned source facts.
Independent review found that metadata checks alone did not protect raw inputs.
The fix uses the existing full-file validator while the input lease is held.
This checks file hashes, material, SOC, and dimensions before state changes.
It avoids a second numerical implementation. The sealed Al wrapper is unchanged.

All 28 dispatcher tests pass. Three independent child-cancellation tests pass.
The root typecheck passed 14 source files. The repository package build passed.
The final whitespace check passed. These tests do not establish Ta convergence.
Only one physical supervisor may run at a time. Root owns shared budget admission.
Ta still needs public input qualification, own initialization and Z, and capacity tests.
No Ta download or physical run occurred.

Read [the dispatcher review](/Users/noahs/omega/sctk-panel-reader-v1/cohort-material-dispatch-v1/INDEPENDENT_REVIEW_001.md).

## Cold candidate accepted at stage 0035

The cold residual fell from 4.4585087e-10 at stage 0034 to 8.2716773e-11.
The fixed residual limit is 1e-10. Stability passes. No higher-mode blocker remains.
The cold eigenvalue is 1.7530198473254737.
Its difference from the informed value is 8.3753e-12, below 1e-8.
Independent full saved-output checks passed for both stages.
The cold candidate is accepted. Its fresh image and final oracle remain required.
Stage 0036 now evaluates the fresh image. No paired endpoint is claimed yet.

The whole host charge through stage 0035 is 22,403 seconds.
Engineering reservations total 4,680 seconds. All 35 stage reviews are complete.
The three-action batch took less than 55 minutes and is closed.
No physics criterion or source changed. All failed and unique evidence remains saved.

The Nb D20 importer now checks 5,733 files and all 58 public input bodies.
Its independent actual readback, 15 tests, and typecheck pass.
The metadata search also passed independent replay and 14 tests.
It imports only the verified 20 K endpoint and retains the original start names.
It leaves 4 K pending. It does not authorize a new temperature or numerical run.
The root final typecheck passed all 16 included source files.

## Nb D at 4 K: point closed after stage 0037

Both starts pass the frozen candidate, fresh-image, and final oracle checks.
The independent whole-point reader also passes. All 37 outer receipts are retained.
The cold eigenvalue is 1.7530198473254737. The informed value is 1.753019847333849.
Their difference is 8.3753e-12, below 1e-8.
The fresh residuals are 8.2716734e-11 and 5.9244114e-11, below 1e-10.
Stability and the conventional-phase tests pass. No represented higher blocker remains.
These checks do not prove that an unrepresented branch cannot exist.

Both values exceed one. The saved, separately checked 20 K values are below one.
This gives a coarse 4–20 K sign interval with a width of 16 K.
It is not the required narrow transition-temperature bracket.
No interaction contrast or complete D reproduction follows from this result alone.
Read [the whole-point proof](nb-attribution-resume-v1/INDEPENDENT_PAIRED_POINT_4K_001.json).

The full host-stage charge is 23,303 seconds.
Engineering reservations total 4,860 seconds. Their sum is 28,163 seconds.
The 43,200-second point cap is unchanged. The unused 15,037 seconds is not transferred.
No native solver or producer lock remains. Root has withdrawn Nb admission for input handoff.
All unique results, failed files, and frozen inputs remain preserved.

The full benchmark still has one completed native bracket and control set out of 14.
The next Al point remains 1.6 K. Its exact input restore is active. No new Al physics has run during this handoff.
A separate reviewed proposal requests new compute for the remaining Nb D search.
It creates no allowance and makes no completion guarantee.

## Input handoff qualification and cancellation finding

Nb is stopped. Independent checks found no producer or open input handle.
The serial cache rule requires the 58 legacy Nb bodies to be absent before Al restore.
The 129 Al bodies total 2,190,295,086 bytes. Their exact hashes are retained.
All unique Nb and Al results remain outside the deletion targets.

Root reserved 2,400 seconds inside the existing Al 300-hour pool.
This includes the 1,920-second restore allowance. It does not add both amounts.
The Al point allowance and physics criteria remain unchanged.
The exact 58 Nb input files were removed after independent preservation checks.
The 129 Al inputs are now being restored. Unique results remain unchanged.

Real cancellation tests found a control bug in the adopted guard.
Its TERM and ALRM handlers raise InterruptedError, an Exception subclass.
The memory monitor can catch that exception and report an unavailable sample.
In simple terms, a stop request can be mistaken for a failed memory reading.
The tests also found that an outer kill can leave a nested child process alive.
The test used harmless children. The test cleaned up its own child afterward.
No active solver or accepted physical output was affected by these tests.

The new handoff path needs a dedicated control exception outside Exception.
The retirement helper will call the unchanged retirement logic in the same process.
This removes the nested child boundary. It does not copy numerical equations.
These fixes passed 41 regression and cancellation tests, a 22-source typecheck,
and the package build. The actual retirement finished in 11.173 seconds.
An independent reader then checked all 9,675 protected files again.
Every hash and file identity matched. All 58 intended targets were absent.
The retired input size was 1,452,686,099 bytes. This is a logical size.
The independent reader did not measure an exact physical recovery delta.

The actual Al numerical chain has a separate SIGINT route.
The watcher forwards SIGINT through the recorder to the executor.
KeyboardInterrupt escapes the monitor catch and triggers native-group cleanup.
All 14 existing lifecycle tests passed in 4.596 seconds.
This does not claim that forced SIGKILL proves nested-descendant cleanup.
The accepted physics and its source seals remain unchanged.
Read [the Al cancellation review](nb-attribution-resume-v1/AL16_CANCELLATION_PATH_REVIEW_001.md).
