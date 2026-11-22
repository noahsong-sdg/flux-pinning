# Independent public-panel result review

**PASS for execution, saved-evidence joins, and the frozen conditional decision rules.**
This does not certify physical accuracy, held-out performance, or universal screening economics. No Julia or material calculation was rerun.

## Evidence checked

- Replayed the unchanged saved reader for all four materials. Each replay equals its saved AUDIT and corresponding PANEL_SUMMARY entry.
- Verified all 55 actual source/input pins, each PROCESS source map, exact Julia command, material, output path, runtime module/entrypoint hashes, Julia 1.10.10, and Julia/BLAS thread counts of one.
- Revalidated both prerequisite qualifications through the actual runner helpers. Each material PROCESS has rc0, accepted=true, matching PID, and an owned-group cleanup result. All four recorded PIDs are absent at review.
- Checked all 48 CASE files, 492 individual point-file joins, native frequency counts/last frequencies, finite positive normal Z, reported eigenpair residuals, bisection trajectories, and resolved-case monotonicity.
- Recomputed raw-spectrum/energy conversion, interpolation, Coulomb conversion, AD temperature, reference gates, and decision labels through the independent Python reader.
- Rehashed all native/cache binary vectors. All four microbenchmarks contain two repetitions with finite, full-vector bitwise equality.
- Ran `python3 -m unittest -v test_panel.py`: all 8 tests passed in 0.324 s. No production source was edited.

Eigenvectors are not retained for material eigenvalue searches. Their reported eigenpair residuals were checked against the frozen gates; they were not independently recomputed from saved eigenvectors.

## Results and resources

| Material | Whole controller seconds | Sampled descendant RSS bytes | Samples/errors | Logical output bytes |
|---|---:|---:|---:|---:|
| Al | 47.705688 | 2325037056 | 178/0 | 90438 |
| SOC-Pb | 31.655690 | 1458094080 | 119/0 | 78198 |
| Nb | 33.205708 | 1355513856 | 124/0 | 84369 |
| V3Si | 35.273959 | 1241563136 | 131/0 | 93656 |

The four measured controller intervals total 147.841045 s. Each is below 900 s; each output is below 64 MiB. Memory was advisory and sampled, not capped. These intervals exclude separate qualification and review work.

All 48 settings were attempted. Of these, 47 produced resolved numerical candidate brackets. The Al μ_AD=.15, grid200/cutoff20 setting refused n=7050 before matrix allocation, above the frozen n≤4096 boundary. Its CASE has zero completed points and retains the exact refusal.

Across 32 coupled screen rows, 22 agree and 10 remain boundary/unresolved. Al contributes six agreements and two unresolved rows. Pb and Nb contribute eight agreements each. V3Si contributes eight unresolved rows. There are no observed false exclusions or unnecessary escalations among the qualified comparisons. This is not a zero-error guarantee over the unresolved rows. The rows reuse spectra, μ values, controls, and screen thresholds; they are not independent statistical trials.

## V3Si diagnosis

All twelve V3Si individual searches resolved within the registered 0.05 K bracket width. There was no failed eigensolve, unbracketed search, or dense-domain refusal. Every μ fails the separate reference condition requiring the cutoff-control interval gap from the primary interval to be ≤0.10 K. All union widths remain below the separate 0.25 K limit.

| μ_AD | Primary cutoff10 bracket K | Cutoff20 bracket K | Interval gap K |
|---|---|---|---:|
| .10 | 45.667988–45.698603 | 45.484295–45.514911 | .153077 |
| .08 | 47.714566–47.746922 | 47.552785–47.585141 | .129425 |
| .13 | 42.796021–42.824257 | 42.626607–42.654843 | .141179 |
| .15 | 41.015691–41.042469 | 40.801463–40.828242 | .187449 |

The grid200→400 primary-bracket shifts are much smaller than these cutoff shifts. The saved evidence therefore identifies cutoff sensitivity as the immediate gate failure. It does not establish whether finite Matsubara truncation, the registered Coulomb-scale conversion, or their combined approximation dominates the remaining shift. The low frequency counts near these crossings make a discretization contribution plausible, not proven.

A minimal follow-up can separately register higher cutoff factors with consistently converted μ_ME, the same spectrum and interpolation, and explicit frequency/memory bounds. Preserve these unresolved outcomes. Do not relax the original gate or silently replace the original reference. No follow-up run is approved by this saved-result review.

## Cost and claim limits

The AD timings are measured call times, not end-to-end jobs. The policy costs are counterfactuals assembled after full evaluation: add common raw-read/preprocessing costs once per material. Escalation uses all three measured case costs; those costs already include their AD evaluations. Repeating them across two screen rows does not create two separately measured jobs. The frozen policy can exclude Al μ=.15 despite its unresolved reference; this is an unvalidated exclusion, not an observed agreement.

Microbenchmark break-even estimates are approximately 1.40, 5.28, 3.39, and 4.18 calls for Al, Pb, Nb, and V3Si. They use only two alternating repetitions and exclude unrelated solver/startup costs. They support exact operator equivalence and descriptive local timing, not whole-solver speedups or stable economic rankings.

These are known public spectra with declared preprocessing and unfitted μ settings. The ME labels describe a conditional continuous zero-gap instability, not experimental Tc or an independent nonlinear validation. The retained qualification console has two Julia soft-scope warnings; their no-demonstrated-math-effect assessment remains in QUALIFICATION_REVIEW.md.

## Immutable evidence hashes

- SOURCES.json: `3e607adae684069de63611dc53e5d3e2ac43277069322874645dc49b80b9e538`
- PANEL_SUMMARY.json: `3d728b37c2daa61679145e86e18f1c32e306549693cd6fe8a8a33443dbe91080`
- Al-001/PROCESS.json: `dfb40c1aa8234dc24be945b8004a99f64396720ab61e92c4cdcffc6785a4dfd5`
- Al-001/AUDIT.json: `7c607ad04372c00efd0a9c15286778e5c57268097b2f8f8cc207af19ef6035ec`
- SOC-Pb-001/PROCESS.json: `c5c8854606001d3b867816ec4cc480d2368c4e41d3e15601bcbfc52c46aa838e`
- SOC-Pb-001/AUDIT.json: `34d9c0a3b1413dbd71d45163268e80b6b0560c9a73cbf410a53ed89f042d4895`
- Nb-001/PROCESS.json: `3242b02c3e4ca35d769e97aa3c2c0ffb1f922e2130c0922232b1b9a2edaeed13`
- Nb-001/AUDIT.json: `a4059bd2556cd46d46c48adbe4edb6ebf3ceec21a77dc1d20bf2a074629114e8`
- V3Si-001/PROCESS.json: `64583b22e8aeb0041da35eb3a5d4b538fb4ac3340517f2da4d68edd4fe358821`
- V3Si-001/AUDIT.json: `7cc6142133f965d1f8dde5b0fb3a54e956199ee35325169b3655e0e2a5b4485c`
