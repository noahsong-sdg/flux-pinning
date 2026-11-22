# Prospective TiN producer-generalization and fixed-screen pilot

Status: registered before the first present-method TiN ME result; no Julia run by author. Separate one300-second batch, no Al budget transfer. Do not add official nonlinear solves to this code. Root and independent preflight must approve source/input pins before Julia; external whole300s supervision is mandatory.

## Why this case, and limits

The prior four-spectrum panel came from one producer and had previously exposed inputs. This is a fifth, previously unused-by-this-ME-method material from qnngroup's distinct public producer. The spectrum and approximate paper parameters are already known, so it is NOT blinded/unknown-label validation. Fixed screens and μ assumptions are frozen before its ME output. No experimental-ground-truth, population-level accuracy or agent-benefit claim follows. AD is the cheap official-tool baseline; the earlier panel found no extra decision value where references qualified. Preserve those results and all failures.

Read existing critique-response-v1/RESULTS.md and public-panel-audit-v1/nbn-followup-v1/TIN_INPUT_SEMANTICS.md. Exact raw source is the latter directory's TiN-prim-a2f-phdos.dat,49,049B/SHA256291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd, publicGit commit5b6bd747f80016da5ccd51db73c110a8ecc6abf6. Preserve all rawbytes/threecolumns unchanged.

## Input and physical contract

Literal ordered header: #E(THz),a^2F,PhDOS(st/THz). Read only columns1–2. Energy-axis THz→meV factor4.13566553853599; amplitude scale1. No targetλ/Tc normalization, spin/DOS factor, or choice fitted to approximate published parameters. Require1,000 increasingfinite rows; negativeα²F rejects. Row0frequency0/α0 and firstpositiveα0 are explicit qualifications. Omit ONLY the zero-frequency row before integration, retaining999positive rawsamples; their first→lastfrequency span defines the primary uniform200/400 grids. The omitted rawlinear segment from0 tofirstpositive is identicallyzero. Piecewise-linear interpolation zero outside this positive support; do not insert a.01meV regrid or extend a low-frequency tail. This domain policy is recorded, not silently inherited from a different producer. All retainedpositivefrequencies exceed native AD's.01meV filter. Input generation/normalization accuracy remains an external physical assumption, not independently certified here.

Use exact qualified public-panel stability/normal-Z/largest-algebraic eigenvalue functions, original IsoME.calc_AD_Tc (full strong-coupling/shape formula), calcLambda and consistentmu_me conversion. Unfittedμ_AD=.10primary/.08/.13/.15 sensitivities. Nominalcutoff10rawΩmax primary and20control, μ_ME=μ_AD/[1−μ_ADln(cutoff/Ωmax)], positivefinite denominator. Actual Matsubara endpoint is firstodd frequency≥nominalcutoff, reported withn. No nonlinear endpoints.

Exactly12roots:4μ×(200/10,400/10,200/20). Initial bracket[max(.1,.5AD),max(.1,2AD)]K, no widening/autotuning. At most12bisections, width≤.05K, n≤4096dense eligibility beforeallocation, eigenpair residual<1e−10, strictstraddle1 and |η−1|>1e−9, finitepositiveZ, sampledmonotonicity. Any capacity/time/bracket/numerical failure remains unresolved, never a physicalnegative.

Qualified scalar reference perμ requires all3brackets resolved, unionwidth≤.25K and primary/control intervalgap≤.10K. Screens4.2/10K with±.25K indifferencebands remain unchanged. Save everybracket, officialAD estimate/labels and AD-versus-ME agreement/falseexclusion/unnecessaryescalation/boundary. Do not adjust thresholds to force a disagreement. μ sensitivity is assumedinteraction variation, not a probability/confidence interval.

## Execution and evidence

One owned300s wholebatch includesstartup/preflight/JIT/compute/reader/source-recheck/cleanup; Julia admits no newroot after270s and checks280s betweenpoints. Root external supervisor is required to stop a blocking kernelcall; internal checks alone do not prove a hard wall bound. Reuse unchanged publicrun.execute/portable-kernel.stop_owned/sleep-inclusive observer.clock and advisory memory monitor. No RSS/headroom/pressure kill. OneJulia/BLASthread; no appquits or simulations outsideTiN.

64MiB outputbound, initialfree≥1GiB+64MiB andmaintain1GiBfloor. No rawcopies/downloads/densematrixserialization. Keepallattempted pointfiles, partial/failed receipts, no retries. Maxn4096densematrix128MiB plusadditional eigensolverworkspace, measuredmemory ratherthancappedRSS. Reuse successful reviewed publicphysical-grid qualification; bind exactPID/command/output/source/module/BLAS evidence. NewTiN parser is source/offline-qualified with rawSHA/header/units/zero-domain regressions; root must inspect firstsavedinputdescriptor before interpretinglabels.

Candidate root command, only after independentpreflight:

```
python3 -B run.py --julia ABS_JULIA --depot ABS_DEPOT --output EXCLUSIVE_OUTPUT --panel-qualification ../public-panel-audit-v1/qualification-001
```

No automaticmaterial selection or extra solve. A future separate official nonlinear two-screen comparison is explicitly outside this registration and requires its own reviewed programme. No agentbenefit claim is made by this pilot.
