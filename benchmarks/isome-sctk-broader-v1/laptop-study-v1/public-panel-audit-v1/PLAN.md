# Prospective public scalar decision panel

Status: candidate, no Julia/material execution approved or performed by this author; Python reader arithmetic smoke checked fixed AD values without a Tc solver. Root and an independent reviewer must approve exact source/runtime pins, batch commands and finite allocation before execution. Existing reliability sources/results remain unchanged.

## Question and fixed inputs

Does full Allen–Dynes (AD), the cheap baseline, make the same computational escalation decisions as converged linearized isotropic constant-DOS ME, and at what total cost? This is one previously exposed four-spectrum panel, not heldout validation, experimental truth or an anisotropic/material-manufacturing claim. Exact raw files/URLs/SHA256/size are retained in MANIFEST.json and never rewritten. Energy axis only: Ry ×13605.662285137 meV. Column2 amplitude unchanged. Clip negative α²F to zero (only Pb has a negative row); no rescaling. Piecewise-linear interpolation, zero outside raw energy bounds. Baseline200/control400 uniform points over inclusive raw [Ωmin,Ωmax]; Ωmax always last RAW frequency, not amplitude-threshold support. All four raw minima exceed the old AD implementation's0.01meV filter. Both methods use the identical grid/ordinates.

Save λ, ωlog, ω2 and AD from the full strong-coupling/shape formula. Report clipping sensitivity on the same grid, plus legacy-left extrapolation on a0.01meV→Ωmax grid separately; this is an explicitly different preprocessing comparison, not an alternative chosen after results. Retain numerical uncertainty if material; never tune preprocessing/μ to measurements.

Fixed unfitted μ_AD values: .10 primary, .08/.13/.15 sensitivities. Phonon reference is raw Ωmax. Cutoff primary10Ωmax, control20Ωmax. μ_ME=μ_AD/(1−μ_AD log(cutoff/Ωmax)); denominator must be positive/finite. This is a cutoff-convention conversion, not fitting or the old bareμ=.3 Nb setup. Matsubara grid follows the reliability implementation exactly, ending at the first positive odd frequency at/above cutoff; report actual final frequency and n.

## Cases, finite domain and decision rules

For each4materials×4μ: (200points,10Ωmax), (400,10), (200,20), total48 cases in four material batches. AD sets the initial search bracket [max(.1,.5AD),max(.1,2AD)]K. AD must be finite/positive and high>low. Endpoint eigenvalues must strictly straddle1 (low>1,high<1). No automatic bracket widening or temperature-floor reduction. At most12 bisections, stop width≤.05K; never accept eigenvalue within1e−9 of unity or residual≥1e−10. Largest ALGEBRAIC symmetric eigenvalue, not largest magnitude. Check all sampled eigenvalues decrease withT; otherwise unresolved.

Dense feasibility domain: n≤4096 before allocating stability matrices or cache. This is a prospective algorithm/domain bound, not an RSS limit. Exceeding it, an unbracketed endpoint, exhausted time, nonmonotonicity or failed numerical evidence is UNRESOLVED, never a negative label. This deliberately permits unresolved low-T Al rather than allocating enormous dense endpoints or inventing convergence. No cached full nonlinear endpoint searches are authorized.

Freeze4.2K primary and10K secondary screens, each ±.25K indifference band. A Tc bracket wholly above upper band means escalate; wholly below lower band means exclude; otherwise boundary/unresolved. A reference label requires all3settings resolved, their union bracket width≤.25K AND each control bracket agrees within.10K with primary (gap between intervals≤.10K). AD is independently classified with the same bands. Report false exclusions (ADexclude/MEescalate), unnecessary escalations (ADescalate/MEexclude), agreement and boundary/unresolved per material/μ/screen. No experimental labels. Count all48cases and all failures; missing cases do not become exclusions.

## Matrix-performance baseline

Separate4material primaryμ=.10/grid200/cutoff10 batches. T=max(AD,.1). Coupling and fresh fixed gap δᵢ=.05ω₀ sin(.7i)/(i+1) computed once. Compare original native scalar operator with qualified exact cache on this physical grid; full Z and gap vectors must be bitwise equal for both reps (saved binary vectors). Warm each route once without timing; alternate native→cache then cache→native,2reps. Report coupling setup, cache construction, warmup, each call, complete process time and peak resident memory from external guard. Save native/cache outputs for independent full-vector comparison; do not time serialization as operator work. Report setup-inclusive break-even only if native−cache per-call saving>0, with cache construction included;2reps is descriptive, not a robust latency distribution. If AD decisions already agree, heavier work adds no observed decision value here.

Comparison with saved Nb nonlinear cost is separately labeled: Tc-only linearized instability and nonlinear fixed-point endpoint solve different tasks/processes/cutoffs/μ. No causal speedup/general accuracy conclusion from that cross-process ratio.

## Execution, storage, accounting and gates

Each MATERIAL is ONE fresh process containing its12 cases and microbenchmark, external complete limit900s including Julia startup/preflight/compilation/read/compute/write/cleanup; internal active phase ceiling850s is supplementary. Use root's existing owned process/deadline cleanup and current advisory-only memory monitor; warning/critical/unavailable memory remains diagnostic, no fixed RSS/headroom abort. Require free disk≥1GiB+64MiB before dispatch, then maintain the1GiB floor and64MiB output bound, periodic output accounting, exclusive output dir, no raw copies/downloads. Max retained batch output64MiB; dense matrices never serialized. One CPU/BLAS/Julia thread. No native/Julia run by author before independent/root GO. Failed outputs retained, no automatic retries. Max4batches×900s=3,600s reserved prospective upper bound, a separate prospective programme, not old Al compute budget; preserve partial cases if the material deadline is reached.

Root must pin panel.jl, qualify.jl, run.py, saved_reader.py, MANIFEST.json, raw files, current-scalar vendor/env/Manifest/cache closure and reliability math qualification before dispatch. A successful matching reliability derivative qualification PROCESS/QUALIFIED receipt is a prerequisite; source inspection alone cannot establish completion. Before material approval, run the separate180s supervised qualify phase (synthetic analytic-moment/AD, interpolation/parser/units, denominator rejection, all-four physical-grid full-vector bitwise benchmark); material execution requires its successful matching PROCESS/QUALIFIED and the existing derivative qualification. Author Python tests are metadata/reader fixtures only; they do not qualify Julia numerical implementation.

Example candidate commands (NOT launch approval):

```
python3 -B run.py qualify --julia ABS_JULIA --depot ABS_DEPOT --output EXCLUSIVE_QUALIFICATION --qualification RELIABILITY_QUALIFICATION
python3 -B run.py material --material Al --julia ABS_JULIA --depot ABS_DEPOT --output EXCLUSIVE_OUTPUT --qualification RELIABILITY_QUALIFICATION --panel-qualification EXCLUSIVE_QUALIFICATION
python3 -B saved_reader.py EXCLUSIVE_OUTPUT/panel Al
```

Use absolute resolved Julia/depot/project paths in the reviewed dispatch; the example requires the external900s owned guard. Reader recomputes case joins/labels from saved evidence, full native/cache bitwise comparisons and all expected-case coverage. Root must attach whole-process/cleanup/memory/disk receipt; inner timings cannot substitute. No new global accounting framework or authority is created here.

Two dense cache matrices at n=4096 require268,435,456B (256MiB) payload; stability/eigensolver workspace is additional and peak memory is measured rather than capped. A future matrix-free solver could address unresolved dense-domain cases but is outside this study. μ sensitivity is physical-assumption uncertainty, not a probability interval.

The observer helper import occurs just before the whole clock begins; it launches no work. All source/qualification preflight, child execution, reader, post-source verification and receipt time are inside the whole interval. Admission rejects preflight≥30s and subtracts actual elapsed from the batch; no clock reset. The final8s are withheld from child execution for strict owned cleanup, monitoring shutdown and receipts.

Frozen AD→ME triage policy: ADexclude stops without ME; AD escalation, boundary or unresolved calls ME. If reference ME remains unresolved the policy remains unresolved. For eachμ/screen, save AD call time and all3ME case times. Policy time is a COUNTERFACTUAL assembled from this full evaluation, not a separately executed workflow: AD time when excluded, otherwise complete ME case time (already includes its AD call); common raw/preprocessing setup is added once per material. Missing cases make measured cost a lower bound, not a speedup claim. Full material PROCESS time includes startup, JIT, all sensitivity cases, benchmarks and IO; do not charge that entire evaluation as an AD-only run. Two cache matrices max256MiB plus additional eigensolver workspace; no RSS termination.

Qualification reuse binds returncode0, strict cleanup receipt, actual child PID, exact Julia command/output path, Julia/BLAS threads, loaded module and both entrypoint/panel hashes. Saved readers recompute physical-spectrum AD joins and exact Matsubara n/last frequency from recorded T/cutoff; finite normal Z is mandatory. Python physical-moment/AD arithmetic smoke is not an ME solve or experimental validation.
