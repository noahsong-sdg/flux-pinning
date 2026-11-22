# Prospective V3Si high-cutoff follow-up

Registered before computation. No Julia/solver run by author. This is a separate180-second programme, not an Al accounting transfer. Original public-panel inputs, sources,48case results and negative10→20cutoff convergence labels remain immutable.

Demonstrated reason: all12V3Si roots resolved individually, but original10Ωmax→20Ωmax gaps≈.129–.187K exceed the frozen.10K gate. Small grid effects do not fix this cutoff error. The follow-up diagnoses higher-cutoff convergence rather than relaxing the gate.

Fixed physical input: exact retained V3Si public rawSHA from original MANIFEST, energy-only conversion13605.662285137Ry→meV, negative clipping and original piecewise-linear200/400 grids over inclusive rawpositive [Ωmin,Ωmax], zero outside. No new low-frequency tail/extrapolation, normalization or fittedμ. Primary support preprocessing gave saved λ3.437834/ωlog13.0831meV versus legacy-left-clipped λ3.814272/ωlog6.69916meV: this physical/input sensitivity remains unresolved even if cutoff convergence passes. Numerical convergence does not qualify microscopic input/experimental accuracy.

Exactly4μ_AD=.10,.08,.13,.15 ×2grids200/400 ×3cutoffs20/40/80rawΩmax=24roots in onebatch. μ_ME=μ_AD/[1−μ_ADlog(factor)], positivefinite denominator. Same AD [max(.1,.5AD),max(.1,2AD)] bracket, at most12bisections, width≤.05K, monotonic sampled eigenvalues, largest algebraic symmetric eigenpair residual<1e−10, |η−1|>1e−9, n≤4096. No bracket widening, retries or changed physics. Capacity/time/endpoint failure is unresolved, never negative. Reuse original raw/spectrum/AD/stability/top_eigen/at_temperature/mu_me exactly via guarded include; no rebinding old SETTINGS. Only explicit follow-up loop/settings are new.

Freeze final high-cutoff gate before outcomes:40→80gap≤.10K at BOTH grids;200→400gridgap≤.10K at BOTH40/80cutoffs; union of those four intervals width≤.25K. All four must resolve. Both20cutoff grids remain diagnostic and all six intervals perμ are reported, including failures. A new qualified high-cutoff label does not retroactively pass the old10/20gate. Screens4.2/10K with±.25K bands unchanged. No experimental truth, unseen holdout or probability interpretation ofμ sensitivity.

Owned whole batch≤180s including startup/preflight/compilation/IO/cleanup; Julia stops admitting roots after150s and checks155s between points. External root-owned watchdog remains required (inner polled checks cannot interrupt a single LAPACK call).64MiB output max; initial free≥1GiB+64MiB and maintain1GiBfloor. Memory advisory only, no RSS/headroom kill. At n4096 each dense matrix128MiB; eigensolver workspace additional, no dense matrices serialized. Retain all attempted pointfiles and partial/failed process receipts. No automatic reruns. Original exact physical-grid operator qualification required before launch, and closure rehashed before/after. One Julia/BLASthread; no unrelated native jobs or app closures.

Root/independent preflight must approve this registration and source pins before any Julia:

```
python3 -B run.py --julia ABS_JULIA --depot ABS_DEPOT --output EXCLUSIVE_OUTPUT --panel-qualification ../public-panel-audit-v1/qualification-001
```

run.py reuses frozen public run.execute, portable-kernel.stop_owned and sleep-inclusive observer.clock/memory sampler. Root must supervise the complete180s externally; do not infer hard supervision from a successful inner receipt alone. Saved reader reconstructs every bisection, physical grid, full point joins, and final gates; all old labels are carried as explicitly unchanged. No numerical execution is authorized by the offline tests alone.
