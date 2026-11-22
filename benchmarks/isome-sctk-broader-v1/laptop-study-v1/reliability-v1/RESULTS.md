# Scalar transition reliability: Nb

## Result

The independent derivative qualification passed all 16 cases.
The worst final relative error was 5.69e-9 against the original native gap map.
The qualification took 34.29 seconds.

The seven-case material study took 66.06 seconds.
Peak sampled descendant RSS was 1.824 GiB, with no sampling errors.
The baseline linearized instability bracket is 15.5234375–15.54296875 K.
It overlaps the earlier nonlinear interval, 15.4375–15.53125 K.
This passes the registered overlap test. The two stopping definitions remain different.

## Numerical controls

| Control | Tested levels | Result |
|---|---|---|
| Matsubara cutoff | 2250, 4500, 9000 meV | Same 0.01953125 K bin |
| Spectral quadrature | 100, 200, 400 points | Same 0.01953125 K bin |

The cutoff conversion kept bare mu and the electronic scale fixed.
The spectral refinement sampled the existing interpolant. It added no physical data.
The controls passed the fixed 0.09375 K midpoint-change gate.
An identical bin does not prove identical transitions or infinite-resolution convergence.

## Assumed interaction sensitivity

| Bare mu | Linearized bracket, K | Allen–Dynes estimate, K |
|---|---|---|
| 0.2 | 16.63672–16.65625 | 16.15678 |
| 0.3 | 15.52344–15.54297 | 15.16095 |
| 0.4 | 14.82031–14.83984 | 14.53187 |

This assumed interaction range moves the prediction by about 1.82 K.
That spread exceeds the resolved numerical changes in this study.
The mu values were not fitted to experiment.
The spread is not a confidence interval or a measured material uncertainty.

## Meaning and limits

The calculation finds a continuous local instability in an isotropic scalar model.
It does not prove global thermodynamic stability or experimental accuracy.
The reader reconstructs every temperature and bracket from saved point records.
It checks sampled monotonicity, not monotonicity at every possible temperature.

Baseline matrix calculations totalled about 6.12 seconds after shared initialization.
This excludes parsing and process startup. It is not an end-to-end speed comparison.
The result motivates testing a direct transition search as a baseline for a Tc-only task.
Accelerating nonlinear iteration alone may be unnecessary for that task.

Read `material-001/AUDIT.json` for reconstructed gates and all case summaries.
Read `qualification-001` and `material-001` for retained numerical evidence.
The public panel and its decisions require a separate registration and review.
No original study, physics criterion, or memory policy was changed.
