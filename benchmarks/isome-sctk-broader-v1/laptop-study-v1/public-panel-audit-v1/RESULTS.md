# Public scalar panel: fixed screens and numerical controls

## Scope

Four sequential material batches completed all 48 registered case attempts.
The total controller time was 147.84 seconds.
The largest sampled descendant RSS was 2.165 GiB, in the Al batch.
No memory observation errors were recorded. User applications remained open.
No DFT, DFPT, nonlinear endpoint search, or native six-material continuation ran.

This panel uses four previously examined spectra from one release.
It is not a held-out material population or an experimental accuracy benchmark.
The fixed primary interaction is mu_AD=0.10. Other values are assumed sensitivities.
These inputs and conventions differ from the earlier bare-mu=0.3 Nb reference.

## Primary scalar results

| Material | Allen–Dynes, K | ME control-envelope, K | Reference status |
|---|---:|---:|---|
| Al | 1.626 | 1.537–1.613 | Numerical controls passed |
| SOC-Pb | 7.078 | 7.064–7.147 | Numerical controls passed |
| Nb | 15.631 | 16.058–16.195 | Numerical controls passed |
| V3Si | 41.800 | Not qualified | Cutoff control failed |

The envelopes include the three registered numerical settings.
They are not experimental confidence intervals.
V3Si individual searches all completed, but completion did not qualify its reference.

## Frozen decision test

The screens were 4.2 K and 10 K, each with a 0.25 K boundary band.
Across four materials and four interaction assumptions, 32 decision rows were evaluated.
There were 22 agreements and 10 boundary or unresolved comparisons.
No false exclusion or unnecessary escalation was observed among comparable qualified rows.
The rows share spectra, assumptions, and screens. They are not 32 independent trials.
No population-level accuracy or exclusion guarantee follows.

Al at mu_AD=0.15 had no qualified reference because one control required n=7050.
That exceeded the declared dense domain, n<=4096, before matrix allocation.
The cheap policy excluded it, but this study cannot validate that exclusion.
The eight V3Si decision rows lack qualified references because cutoff controls failed.

Where references passed, AD already supplied the same fixed screen decisions.
The heavier calculation added no observed decision change on those rows.
These screens are computational triage examples. No experimental user decision was validated.

## Why V3Si failed

Its 200-to-400-point changes were small.
The gaps between 10x and 20x cutoff intervals were 0.1294–0.1874 K across mu values.
Those exceed the frozen 0.10 K control tolerance.
The original V3Si references therefore remain unresolved.
A separate higher-cutoff study must retain these failed gates and original labels.
Cutoff sensitivity does not by itself prove the complete physical cause.

## Performance and preprocessing

Native and cached operators matched bitwise on all four physical grids.
Two repetitions alternated execution order after warmup.
Mean per-call savings were about 903 microseconds for Al and 3.6–7.1 microseconds elsewhere.
These are descriptive operator measurements, not end-to-end application speedups.
Cache construction and common setup are recorded separately.
The selective AD-to-ME policy was not independently executed.
Its saved cost estimates are counterfactual sums from the complete evaluation.
Do not claim measured deployment savings from those sums.

Pb's negative ordinate was clipped under the explicit frozen policy.
Clipping changed the recorded spectral coupling by about 5.5e-6.
The raw data remain intact.
V3Si's legacy low-energy extrapolation changed spectral moments substantially.
Those moment differences do not directly establish a Tc difference.
The native AD routine also has a low-energy filter; its convention must remain explicit.
Input physical validity and source-DFPT convergence were not independently established.

## Reproduction and review

Read `PLAN.md` for frozen settings and `PANEL_SUMMARY.json` for reconstructed decisions.
Read `RESULT_REVIEW.md` for the independent 48-case and 492-point audit.
The four material output folders retain all case records and full-vector benchmark evidence.
The qualifier's two Julia global-scope warnings remain documented in its review.
They were not failed assertions or solver warnings; numerical checks completed successfully.
The package uses local pinned paths. Clean-host portability remains a release gate.
Nothing was published or sent upstream.
