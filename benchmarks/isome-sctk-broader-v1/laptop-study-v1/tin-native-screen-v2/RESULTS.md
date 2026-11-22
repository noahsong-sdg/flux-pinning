# TiN native solver cross-check

Status: completed bounded diagnostic. Physical validation remains on hold.

## Result

The unchanged pinned IsoME nonlinear routine converged at both registered temperatures.
It used the same spectrum, cutoff, and Coulomb values as the primary linearized calculation.
Both methods classify both temperatures below their model transition.

| Temperature, K | Native gap, meV | Native Z at first frequency | Linearized largest eigenvalue | Comparison |
|---:|---:|---:|---:|---|
| 4.2 | 4.046632377 | 1.884987382 | 1.700456083 | Agreement |
| 10.0 | 3.984951715 | 1.884096658 | 1.354014229 | Agreement |

The nonlinear routine starts from its native BCS gap estimate at each temperature.
Each point runs in a fresh process. There is no continuation from the other temperature.
The linearized criterion is an eigenvalue above one.
The nonlinear classification requires the explicit native convergence message and a finite gap at least 0.01 meV.
The declared native relative-change tolerance is 1e-5.

The largest reported eigenpair residual is 1.47e-15.
The Matsubara counts are 365 and 154. The nominal cutoff is 827.133107707 meV.
As declared, the last retained odd frequency can exceed the nominal cutoff.
The Coulomb term acts on all retained frequency columns in both methods.

These two points do not measure or independently confirm the full transition bracket.
The pinned nonlinear routine returns the first Z and gap values, not its complete final vectors.
No full-vector nonlinear residual certification is claimed.
The source paper's approximate 9 K TiN parameter remains unmatched.
No result here establishes experimental accuracy or a TiN device operating temperature.

## What changed after the failed first version

The first adapter omitted a required console initialization call.
The native parser normally calls initOutputTable, formatTableHeader, then printStartMessage.
The last call sets the separator used to print the temperature heading.
Without it, the heading failed before native kernel construction or gap iteration.

In simple terms, the adapter skipped a setup step for text output.
The correction restores the native sequence in one small helper shared by the regression and driver.
It does not change the solver, equations, interpolation, initialization, or acceptance tolerances.
This is preferable to copying separator widths or patching native formatting code.
The native initializer keeps the adapter consistent with the pinned solver's own lifecycle.

The real-Julia regression first reproduced the old exception.
It then rendered both registered headings with the corrected initialization.
It verified unchanged arguments and arrays. It ran no nonlinear solves.
The failed version, source pins, traces, and receipt remain intact.
Both corrected points use energy and spectrum arrays byte-identical to those saved before the first failure.

## Runtime and memory

| Stage | Recorded controller time, seconds |
|---|---:|
| Preserved failed v1 attempt | 32.157 |
| Real console regression | 27.967 |
| Two-point v2 diagnostic | 62.648 |
| Native diagnostic programme total | 122.773 |

The total stays below the original 900-second active ceiling.
The receipts record elapsed time immediately before final receipt serialization.
The separate 12-case linearized TiN screen took 31.285 seconds.
Do not compare its full-search workload with two native points as a speedup benchmark.
The native timing includes two fresh starts and readback.
The linearized timings inside the native processes exclude common setup and benefit from prior work.
They are not an independent end-to-end timing arm.

Peak sampled descendant RSS in the retry was 1.765 GiB.
No memory observation error was recorded. The advisory memory policy was unchanged.
No user application was closed by this work.
The two children exited with code zero.
The cleanup receipts retain the qualified no-live-group-members permission-denial condition.

## Meaning for the project

This checks a pinned native-routine adapter at two fixed temperatures.
It is not a benchmark of the official default CLI or a blinded agent usability test.
Shared preprocessing is intentional: the default parser would resample the spectrum and infer a different Coulomb reference.
Read [the input results and physical limit](../tin-screen-v1/RESULTS.md).

The three comparisons answer different questions:

| Comparison | Supported inference |
|---|---|
| Allen–Dynes versus linearized ME at the fixed screens | No observed added ME decision value on this input and the declared assumptions. |
| Pinned nonlinear ME versus its linearization at 4.2 and 10 K | The saved operational classifications agree under matched finite-model inputs. |
| Present ME envelope versus the paper's approximate 9 K parameter | A large unresolved difference between unmatched physical specifications. |

Do not tune mu, rescale the spectrum, add a hot endpoint, or claim an upstream physics bug from this study.
The bounded diagnostic is closed. No further TiN run is registered.

## Reproduction and checks

Read PLAN.md, PREFLIGHT.json, and the saved EXECUTION_001.log for exact arguments.
Read [the console regression review](SMOKE_REVIEW.md) and [independent saved-result review](RESULT_REVIEW.md).
Fifteen Python regression tests and four Python syntax checks passed before execution.
The real console regression passed before either corrected nonlinear solve.
Final package checks are in ../tin-screen-v1/final-checks/CHECKS.json.
The tracked-HEAD package build passed in a temporary checkout.
The typecheck retains one existing unrelated failure at src/flux_pinning/environment.py:17, metadata.
Dirty user work remains preserved. Full repository success is not claimed.
