# Independent derivative qualification review

Decision: **PASS. GO for one registered seven-case material diagnostic under the unchanged 900-second bound.** A timeout or unresolved case remains a failed or partial study; no automatic retry is approved.

I independently ran `python3 -B read_results.py qualify qualification-001`. It reproduced saved `AUDIT.json` and accepted exactly the 16 registered derivative cases. The cases cover n=8,32; T=10,16 K; mu_ME=0,0.3; and two signed directions. Each retains three finite difference errors. Every final error is below 1e-6 and below its largest-step error. The worst final error is 5.686046757289144e-9; the largest saved eigenpair residual is 6.462946106895077e-16.

The exact source also checks normal-state Z against the original native callback, matrix symmetry and similarity to the analytic Jacobian. Its rank-one, algebraic-eigenvalue-selection and zero-interaction assertions precede successful qualification output. These are finite-model implementation checks, not material validation.

All six sealed source pins match current bytes and the process source map. The process record has the correct qualification phase, actual study path/output command, Julia startup flags and zero return code. The saved runtime passes the reader's Julia 1.10.10, single-thread, module-hash and study-hash checks. PID 29778 is absent at review. Cleanup records the Darwin permission-denied case with no live group members.

The checked interval is 34.287393083330244 seconds, below 180 seconds. Sampled descendant RSS peaked at 1,309,442,048 bytes over 127 samples, with no observation errors. Memory remains advisory. This is not a material memory bound. No Julia, derivative or material calculation was rerun by this reviewer.

The material gate covers baseline, two cutoff controls, two interpolant quadrature controls and two bare-mu sensitivities. Keep cutoff-dependent Coulomb conversion and native spectrum identity. The saved reader must distinguish completed valid records, nonlinear-interval overlap and numerical-control qualification. A discrepancy or failed sensitivity gate must remain visible. The 200/400-point controls add quadrature samples of an existing interpolant; they add no measured spectral information. The eigenvalue crossing concerns continuous local instability of this scalar finite-cutoff model, not thermodynamic or experimental Tc.

The registered 64 MiB output threshold and 1 GiB free reserve are polled; memory is advisory. Source preflight and receipt/cleanup tails are outside a hard whole-process deadline guarantee. No earlier acceptance criteria are changed. Future public-panel proposals are outside this approval.

## Evidence hashes

- `SOURCES.json`: `11e4fb33320a4e6accc1daaa1268847baeeccd82c83d522c96aaa7c01761fabc`
- `qualification-001/PROCESS.json`: `2a17d50293369dfcd94f50d10740e842bde44d0c71d7d84cc21613be5522935b`
- `qualification-001/QUALIFIED.toml`: `b586dd077d6fca2c2d0254c45f5d1537c9cc70c830b7f5a79129907bb62d11a8`
- `qualification-001/AUDIT.json`: `2f1ffa0e9fbe20ae51ae4db7ab6a10d8b010166d5c920d29e4ed3de98a51cff0`
