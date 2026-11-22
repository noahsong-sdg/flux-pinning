# Independent linearized material result review

Decision: **PASS for the registered finite-model diagnostic and its numerical-control gates.** This does not establish experimental accuracy, thermodynamic stability, or a complete error bound.

I independently ran `python3 -B read_results.py material material-001`. It reproduced saved `AUDIT.json`. All seven cases have the registered endpoints and ten bisections. All 84 point records join their case summaries exactly. The reader verifies finite eigenvalues, distance from unity, residual bounds, native Matsubara counts, sampled monotonicity and final interval widths. The largest saved eigenpair residual is 8.61423159983286e-15. Grid sizes range from 174 to 4157. Normal-state minimum Z values are finite and positive; last frequencies follow the native ceil-based cutoff rule.

| Case | Continuous-instability bracket (K) |
| --- | --- |
| Native baseline, bare mu 0.3, cutoff 9000 meV | 15.5234375–15.54296875 |
| Cutoff 2250 meV | 15.5234375–15.54296875 |
| Cutoff 4500 meV | 15.5234375–15.54296875 |
| Interpolant quadrature, 200 points | 15.5234375–15.54296875 |
| Interpolant quadrature, 400 points | 15.5234375–15.54296875 |
| Bare mu 0.2 | 16.63671875–16.65625 |
| Bare mu 0.4 | 14.8203125–14.83984375 |

All intervals have width 0.01953125 K. The numerical controls occupy the same search bin. This is agreement at the registered temperature resolution, not exact equality of their crossings or eigenvalues. The specified highest-level midpoint-change tests pass. They do not establish convergence at infinite cutoff or with new measured spectral information.

The baseline overlaps the earlier nonlinear operational interval, 15.4375–15.53125 K. Its eigenvalue crossing and the previous 0.01 meV gap-threshold termination are different estimands. Their overlap is the registered resolution check; it does not turn either interval into experimental uncertainty. The old results and acceptance rules remain unchanged.

The bare-mu cases are assumed interaction sensitivities. They are not uncertainty samples or an interaction-attribution experiment. The native Allen-Dynes estimates are recorded without fitting: baseline 15.160952587009684 K, bare mu 0.2 at 16.156776755910002 K, and bare mu 0.4 at 14.531865303142139 K. Their differences from the eigenvalue crossing are method comparisons, not independent evidence of physical accuracy.

## Input, source and process joins

The saved 100-point processed spectrum reproduces both exact array hashes from the previously accepted native-v2 parser qualification. The raw input and current source contract remain unchanged. All six study pins match current bytes and the process source map. The saved runtime passes exact Julia 1.10.10, single Julia/BLAS thread, module and study-source checks.

Cutoff-dependent mu_ME matches the fixed-bare-mu formula in every case: 0.20725439243653287 at 2250 meV, 0.2420228641053605 at 4500 meV, and 0.2908080928150608 at 9000 meV for bare mu 0.3. Recorded mu_AD values agree with the parsed support convention. The 200/400-point controls resample the native processed interpolant, rather than adding spectral measurements.

The material process has the exact phase, study/environment/output command, zero return code and accepted receipt. It completed in 66.05699758324772 seconds, below the 900-second bound. Saved files total 46,435 logical bytes, below the 64 MiB polled threshold. Sampled descendant RSS peaked at 1,958,723,584 bytes (about 1.824 GiB) over 246 samples, with no errors. Memory remains advisory. Cleanup records the Darwin no-live-group-members case; PID 38212 is absent at review.

This is a saved-evidence review, not a second eigenvalue calculation. Eigenvectors are not retained for independent residual recomputation; the residual records rely on the pinned, derivative-qualified implementation. No Julia, nonlinear solve, material rerun, or reference edit was performed. Polling does not prove continuous disk headroom, and receipt/cleanup tails are outside a hard whole-process deadline guarantee.

## Evidence hashes

- `SOURCES.json`: `11e4fb33320a4e6accc1daaa1268847baeeccd82c83d522c96aaa7c01761fabc`
- `material-001/PROCESS.json`: `09d556c85c12c5403474ecb078c617f54fd590a3333aac93196e7879555a3f64`
- `material-001/AUDIT.json`: `d00acd660c527042139fd3bfa39ba87a4d555b809700abfd2d085eea5094169f`
- `material-001/processed-spectrum.dat`: `7479e30cb7665f3e558eea4067db963a7de15e9aa7704f001d46fca304dc6f98`

The public-panel proposal is a separate study and needs its own preflight.
