# TiN: public-input screen and limits

Status: 21 November 2026.

## Purpose

Test the frozen scalar method on a material from a second public data producer.
Keep the existing 4.2 K and 10 K screens. Do not choose a threshold after the result.
This is a computational verification task. It is not a TiN device recommendation.

The raw spectrum and approximate paper parameters were already examined.
The present ME results were not known when the protocol and code were committed.
This is a new-input-producer check, not a blinded accuracy trial.

## Results

All 12 registered searches completed. All four references passed the finite numerical controls.
The independent review checked 144 saved point joins, the input descriptor, and the execution receipt.

| Assumed mu_AD | Allen–Dynes, K | ME control envelope, K |
|---:|---:|---:|
| 0.10, primary | 24.994 | 24.396–24.506 |
| 0.08 | 27.911 | 27.162–27.325 |
| 0.13 | 20.847 | 20.562–20.684 |
| 0.15 | 18.241 | 18.232–18.339 |

Both methods place the transition above both fixed screens in all four assumptions.
The eight comparisons agree. They share one spectrum and are not independent trials.
The fuller calculation adds no observed decision change on these screens.
These numerical envelopes are not experimental confidence intervals.
The Coulomb values are assumptions, not calibrated probabilities.

The whole batch took 31.285 seconds, including startup and readback.
Peak sampled descendant RSS was 1.355 GiB. The observer recorded no errors.
The memory policy was unchanged. User applications remained open.
The child exited with code zero. The reader verified the runtime identity and saved outputs.
The cleanup receipt records permission denial with no live process-group members; independent review checked the child PID was absent.

## Input and model

The exact author file contains 1,000 rows, with frequency in THz and alpha2F in column two.
Only the energy axis was converted, using 4.13566553853599 meV per THz.
The amplitude was unchanged. No fit to a target coupling or temperature was made.

The zero-frequency row was omitted before integration.
Its next raw ordinate is also zero, so the omitted linear segment has zero weight.
The remaining positive support was interpolated onto 200 or 400 uniform points.
The function is zero outside the declared support.
The maximum energy is 82.713310771 meV.

The calculation assumes an isotropic gap, constant electronic density of states,
phonon-mediated attraction, and a scalar Coulomb pseudopotential.
The nominal Matsubara cutoffs are 10 and 20 times the maximum phonon energy.
The Coulomb value is converted consistently for each cutoff.
The transition criterion is the largest algebraic eigenvalue crossing one.
Read PLAN.md for the complete frozen tolerances and stop rules.

## Physical validation is on hold

The source paper lists TiN at 9 K in its material table.
It describes superconducting parameters from a BCS self-consistency treatment and DFPT.
That is not the same specification as the present assumed-Coulomb ME calculation.
The table is not a matched experimental reference for this test.

The difference is large enough to change the 10 K screening decision.
Do not dismiss it as a film-versus-bulk effect without evidence.
The exact public file, its declared units, and our conversion have been checked.
The full file-to-paper-temperature calculation has not been recovered as an executable matched protocol.
Thus numerical qualification does not establish that this spectrum and model predict physical TiN temperatures.

Read [the source paper, material table and methods](https://arxiv.org/html/2501.13791v3#A1.SS5).
Read [the provenance review](PROVENANCE_RESULT_CHECK.md). No parameter will be changed to force agreement.
A separate fixed-temperature native-API comparison can test our implementation of the same finite equations.
It cannot resolve the missing physical match by itself.

## Evidence and conclusion

Read [the independent result review](RESULT_REVIEW.md), [machine-readable results](result-001/AUDIT.json),
and [scientific scope review](SCIENTIFIC_SCOPE.md).
Seven offline regression tests passed before the calculation.
The original four-material results and labels remain unchanged.

This study extends the numerical test to a second producer.
It does not yet support a new physical TiN result, a safe material-exclusion rule,
or a claim that the checked tool helps users more than the official tool.
Do not expand the TiN compute campaign or tune its inputs on this evidence.
