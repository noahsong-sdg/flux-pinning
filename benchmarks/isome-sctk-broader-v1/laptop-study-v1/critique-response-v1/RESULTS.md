# Critique response: a bounded first study

Status: 21 November 2026. This study is separate from the paused six-material native SCTK programme.
It uses public processed interaction inputs. It does not run DFT or DFPT.
All old results, failed controls, and unfinished checkpoints remain preserved.

## What we tested

| Objection | Test performed | Result and limit |
|---|---|---|
| A faster solver can reproduce the same wrong result. | Derive the zero-gap Jacobian and check it against the original nonlinear map. | All 16 derivative cases passed. The Nb transition brackets overlap. This is a local instability check, not an experimental test. |
| Numerical error can look like an interaction effect. | Change cutoff and spectral quadrature separately. Change Coulomb strength in separate arms. | The seven Nb searches passed the finite controls. The assumed interaction range changes the result by about 1.82 K. This range is not a confidence interval. |
| The baseline may be too expensive. | Compare Allen–Dynes with linearized ME at two fixed screening temperatures. | The cheaper estimate gives the same decisions on all 22 qualified comparable rows. There are 10 boundary or unresolved rows. |
| One material is insufficient. | Run 48 case attempts on four public spectra. | Al, SOC-Pb, and Nb pass the primary numerical controls. V3Si fails the original cutoff control. All four inputs were previously examined and come from one release. |
| A material whitelist hides input assumptions. | Test a format-based input checker on five public spectra, including TiN from another producer. | Five inputs pass structure and declared-unit checks. This does not certify their physical normalization or qualify a TiN transition temperature. |
| Different physical assumptions make comparisons misleading. | Pin source, units, spectra, Coulomb conversion, cutoff, and grids. | Matched arms share these settings. The new panel is explicitly separate from the earlier bare-mu Nb study. |
| Speed alone does not help a user. | Use fixed screens at 4.2 K and 10 K, with a 0.25 K boundary band. | No added decision value from ME was observed where references qualify. These are computational screening examples, not validated experimental decisions. |
| Infrastructure can replace scientific progress. | Bound runs and retain unresolved outcomes. | The two new physics studies took 66.06 and 147.84 seconds. A separate cutoff follow-up took 31.57 seconds. No long native continuation ran. |

The 32 decision rows share four spectra and several assumptions. They are not 32 independent trials.
No population-level exclusion guarantee follows from this panel.

## Independent transition test

The linearized calculation asks when a small superconducting gap can grow.
It finds where the largest algebraic eigenvalue of the zero-gap map crosses one.
It uses a symmetric matrix related to the native Jacobian by a change of variables.
The criterion is not the spectral radius.

The baseline Nb bracket is 15.5234375–15.54296875 K.
It overlaps the native finite-gap operational bracket, 15.4375–15.53125 K.
The methods have different stopping definitions. Agreement does not make those definitions identical.
The worst final derivative-check relative error was 5.69e-9.
The cutoff and quadrature controls landed in the same 0.01953125 K bin.
This does not prove exact equality or convergence at infinite resolution.

Read [the derivation, controls, and review](../reliability-v1/RESULTS.md).

## Four-material scalar panel

Primary interaction: mu_AD=0.10. Values are calculated temperatures in kelvin.
The envelopes combine the registered numerical settings. They are not experimental uncertainty intervals.

| Material | Allen–Dynes | Linearized ME envelope | Original reference |
|---|---:|---:|---|
| Al | 1.626 | 1.537–1.613 | Qualified |
| SOC-Pb | 7.078 | 7.064–7.147 | Qualified |
| Nb | 15.631 | 16.058–16.195 | Qualified |
| V3Si | 41.800 | Unresolved | Cutoff control failed |

One Al sensitivity control exceeded the declared dense-matrix domain before allocation.
It remains unresolved. It is not evidence for a negative physical result.
The panel took 147.84 seconds in four serial batches.
The largest sampled descendant RSS was 2.165 GiB. Memory observation recorded no errors.
User applications remained open. The existing advisory memory policy was unchanged.

Read [the panel results and saved-output review](../public-panel-audit-v1/RESULTS.md).

## Separate V3Si cutoff follow-up

The original 10-to-20 cutoff comparison failed the 0.10 K tolerance.
A separately registered study used 20, 40, and 80 times the maximum phonon energy.
Each cutoff used 200 and 400 spectral points, at four assumed Coulomb strengths.
The Coulomb conversion remained consistent with each cutoff.

All 24 searches completed. All four new 40-to-80 cutoff and grid-control envelopes passed.
The primary envelope is 45.438009226–45.499260193 K.
The batch took 31.57 seconds and sampled 1.415 GiB peak descendant RSS.
The original unresolved labels remain unchanged.
Passing these finite checks does not establish physical normalization, low-energy spectral validity,
an infinite-cutoff limit, or agreement with experiment.

Read [the separate plan](../v3-cutoff-v1/PLAN.md), [saved audit](../v3-cutoff-v1/result-001/AUDIT.json),
and [independent result review](../v3-cutoff-v1/RESULT_REVIEW.md).

## Input checker fix

The first draft checked for unit words anywhere in a header.
That could accept swapped columns and then convert the wrong numbers.
In simple terms, it recognized the labels but did not check their order.
The fix checks the ordered header and reads only the two declared data columns.
Regression tests include swapped headers and extra unused columns.
This small change enforces the input contract without adding a material-name rule.

The checker accepts new material names in the two supported formats.
It requires a hash, a source declaration, an explicit normalization declaration,
and an explicit policy for negative ordinates.
Those declarations are not independent certification of the source or its physics.
Read [the checker, tests, and review](../input-semantics-v1/README.md).

## What to build next

The evidence supports a small tool for checked downstream scalar calculations.
It does not yet support a general materials-discovery or experimental-accuracy claim.
For a transition-only task, test the linearized route before spending effort on nonlinear kernel speed.
For a coarse screen, test whether Allen–Dynes already answers the decision.

The next useful gate is a prospective public-input task with a fixed decision near a method disagreement.
Freeze the input conventions, numerical controls, and success criteria before calculating its result.
Then compare the checked workflow with the official-tool workflow on the same task.
Measure failed attempts, manual corrections, total elapsed time, and the final evidence quality.
Do not select a threshold after seeing which answer changes.

Before release, run the package on a clean second host and remove its absolute-path dependence.
The four-material panel does not test portability, agent benefit, or user demand.
The six-material native interaction benchmark remains paused and incomplete.
No result was published or sent upstream.

## Checks

Five Python test groups passed 40 tests before the cutoff follow-up.
The follow-up adds five passing offline tests. Independent review passed all 24 roots and 312 saved point joins.
Read CHECKS.json and the study review files for commands and scope.
The tracked-HEAD package build passed in an isolated temporary checkout.
The tracked-HEAD typecheck failed on an existing unrelated missing annotation:
src/flux_pinning/environment.py:17, metadata.
The dirty user work was preserved. The full repository is not reported as passing.
