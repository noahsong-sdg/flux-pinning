# Optimization frontier for an Apple Silicon SCDFT benchmark

Date: 26 November 2026. This is a feasibility decision, not a solver launch or
an accepted new physical result.

## Decision

The project is inside the proposed three-to-four-order-of-magnitude research
envelope. In fact, the measured gap is much smaller. Using the independently
accepted Nb-D 4 K point as the only complete native cost anchor, the unfinished
13 model sets require approximately 842, 1,346, or 4,039 Nb-equivalent laptop
hours under lean, expected, and registered worst-case point counts. Relative to
a transparent 200-hour timeliness reference, these are gaps of 0.62, 0.83, and
1.31 orders of magnitude.

This is not a forecast for the other materials. Their active-state counts and
convergence behavior have not been measured. The result establishes something
more limited and useful: the programme is close enough that a serious
optimization effort is rational, but no evidence supports a 1,000–10,000x
end-to-end claim.

The strongest credible public contribution is an exact, profile-guided native
operator improvement: cache the pair-geometry path, qualify parallel tile
construction on Nb, and reduce operator-image count with a certified eigensolver
or continuation method. The next experiment must measure the component fractions
of one bounded saved-state action before any combined speedup is claimed.

## Verified machine and execution anchor

- Apple M5, 10 logical CPUs, 32 GiB RAM.
- macOS 26.6.2, build 25G83.
- Accepted Nb-D 4 K paired point: 23,303 seconds (6.473 hours) of canonical
  complete HOST charge.
- Cold start: 14 operator applications and one rotation.
- Informed start: 10 operator applications and one rotation.
- Stages 29–37 contain seven native actions with a median complete HOST interval
  of 765.914 seconds and range 749.393–777.517 seconds.
- Maximum sampled process-group RSS across those stages: 340,000,768 bytes.

The point cost includes work required for acceptance; the seven-stage median is
the smaller development-kernel metric. Neither is machine-wide CPU time.

## Retrospective holdout

The median complete interval from stages 29–32 predicts later native stages
34–36. The predicted interval is 771.066 seconds; actual intervals are 750.144,
753.965, and 749.393 seconds. The maximum absolute percentage error is below
3 percent.

This supports using the Nb action time as a stable local anchor. It is a
retrospective temporal holdout, not a prospectively frozen experiment, and it
does not validate scaling to another material. A prospective material or grid
holdout remains mandatory before an optimized production schedule.

## Remaining workload

The schedule permits different point counts depending on bracket expansion and
whether controls require complete searches.

| Scenario | Points per unfinished set | Remaining points | Nb-equivalent hours | Orders above 200 h |
|---|---:|---:|---:|---:|
| Lean | 10 | 130 | 841.5 | 0.62 |
| Expected planning case | 16 | 208 | 1,346.4 | 0.83 |
| Registered worst case | 48 | 624 | 4,039.2 | 1.31 |

The expected case would take about 673, 269, or 135 laptop-hours at exact
end-to-end improvements of 2x, 5x, or 10x. The worst case would take about
2,020, 808, or 404 hours. A 1,000x improvement would reduce the expected case
to 1.35 hours, but there is no present mechanism or lower-bound argument that
supports that number.

## Structural scaling facts

The public metadata permit only rough state and pair-count proxies. They are not
runtime predictions.

| Material | bands × k | Pair proxy versus Nb | Public input bytes |
|---|---:|---:|---:|
| Nb | 13,312 | 1.00 | 1,452,686,099 |
| Ta | 13,312 | 1.00 | 1,451,484,105 |
| SOC-Pb | 11,664 | 0.77 | 2,838,702,337 |
| beta-Sn | 6,750 | 0.26 | 1,064,664,201 |
| V3Si | 25,375 | 3.63 | 8,273,142,305 |

V3Si is the largest visible case by this proxy, but the native active-state
filter, mode count, slab expansion, and convergence path can change the actual
ratio. Extrapolating its runtime from input bytes alone would be unjustified.

## Execution-path diagnosis

The current operator is already matrix-free at the full-operator level. It
constructs a bounded tile, applies that tile to a block of vectors, and releases
it. For every tile it still traverses approximately 66,867 by 67,940 active
state pairs in Nb—about 4.54 billion pairs for a full pass. The pair loop:

1. expands or selects the interaction slab;
2. maps state and band indices;
3. accumulates phonon-mode contributions;
4. evaluates a cached electronic kernel table and live coefficient contraction;
5. stores both directional tile values;
6. applies the tile to all trial vectors with BLAS.

The expensive tile construction is outside the vector loop. That explains why
doubling block width from 8 to 16 changed saved native wall time from 782.83 to
835.84 seconds: throughput per vector improved by about 1.87x. This improvement
is already part of the block execution design and cannot be counted again as a
new speedup.

The code already contains exact electronic-table and finite-temperature phonon
caches. Earlier phonon-cache gains therefore also belong to the baseline.

## Optimization ledger

| Candidate | Direct evidence | End-to-end status | Credible role |
|---|---|---|---|
| Wider vector blocks | 1.87x vector throughput from saved 8/16 runs | Already represented in current design | Tune only after memory profiling |
| Four-worker backend | 2.04–2.13x on matched Al actions | Not qualified for Nb/current runtime | Highest-priority exact backend candidate |
| Exact geometry-map reuse | 6,886x for the isolated map operation | Component fraction unmeasured | Potentially large only if mapping dominates |
| Existing phonon reuse | About 1.25x in an earlier subset test | Already present in baseline | Do not count again |
| Saved-reader memory rewrite | About 54% lower RSS on its probe | Reader only, not native operator | Useful for portability, little action-time effect |
| Informed start | 10 versus 14 applications at Nb-D 4 K | Seed construction not free; one point | Evidence for recycling, not a universal ratio |
| Sparse intermediate representation | Literature establishes large frequency-count reductions | Current native bottleneck uses nmf 10/12 and pair traversal | Important for low-temperature extensions, not yet this bottleneck |
| Low-rank/tensor compression | No singular-spectrum or decision-error measurement | Unqualified | Research hypothesis only |
| Jacobi–Davidson/LOBPCG/preconditioning | Standard matrix-free eigensolver methods | No matched SCTK result | Test by operator-image count and full residual |
| Certified temperature continuation | Adjacent points share physics structure | No frozen derivative/monotonicity certificate | Could reduce point count after proof |

### Amdahl boundary

The isolated geometry-map speedup is 6,886x. Its possible total effect depends
entirely on the unmeasured baseline fraction `f`:

| Baseline fraction in mapping | Maximum total speedup |
|---:|---:|
| 10% | 1.11x |
| 50% | 2.00x |
| 90% | 9.99x |
| 99% | 98.6x |
| 99.9% | 873x |

Thus a thousandfold total gain would require essentially all current runtime to
be in the accelerated path. The existing records do not show that. Component
timing is the immediate information bottleneck.

## Optimization frontier

### Qualified frontier

No replacement backend has a qualified end-to-end improvement over the current
Nb runtime. The defensible qualified factor is therefore 1.0x.

### Near-term exact frontier

A 2x result is credible because a matched four-worker backend has already shown
roughly that factor on Al. It still requires an Nb source seal, matched operator
images, residuals, resource accounting, and a held-out native action.

### Research frontier

A combined 5–10x is plausible but not established. It would require distinct,
non-overlapping gains from:

- exact pair-geometry or slab reuse after component profiling;
- a qualified parallel tile backend;
- fewer operator images through preconditioning or subspace recycling;
- fewer temperature points through certified continuation.

The gains must be measured on complete accepted-result cost. They cannot be
multiplied from isolated microbenchmarks.

### Unsupported frontier

No evidence currently supports 100–10,000x. Frequency compression is mature and
scientifically important, but the present operator already uses small `nmf`
values and spends its visible work over billions of state pairs. Low-rank or
tensor structure in those live pair coefficients has not been measured.

## Go/no-go by scientific target

| Target | Decision | Reason |
|---|---|---|
| Scalar IsoME panel | Complete | Already independently audited |
| Deep Nb anchor | Go now | Accepted points and bounded native route exist |
| Nb A/B/C/D attribution | Go after exact 2x backend pilot | Hundreds, not thousands, of Nb-equivalent hours at current cost |
| Reduced native cohort | Research go | Inside the 3–4 OOM envelope; material scaling needs pilots |
| Full 14-set benchmark | Conditional go | 0.62–1.31 OOM above 200 h before material scaling; not timely today |
| 1,000x optimization programme | No-go as a claim | No measured bottleneck fraction or compressibility evidence supports it |

## Bounded next experiment

Do not launch another search point. Use one immutable saved-state operator action
with the original source and a separate diagnostic executable.

1. Add timers around slab expansion, pair geometry, phonon accumulation,
   electronic contraction, tile storage, BLAS application, serialization, and
   independent readback.
2. Keep the existing action time, memory, and output ceilings.
3. Run one baseline diagnostic action and publish the component fractions.
4. Implement only exact geometry reuse and the already studied parallel tile
   route in isolated candidates.
5. Require matched operator images and decision-level residuals.
6. Freeze a prediction for a different saved action before running it.
7. Adopt a candidate only if the held-out complete HOST interval improves and
   every scientific acceptance check remains unchanged.

This experiment distinguishes whether the project needs systems work, a new
eigensolver, or genuine kernel compression. Without it, further optimization
claims are speculation.

## Public contribution

The most defensible contribution is not “SCDFT made 1,000x faster.” It is a
reproducible method for taking a multi-billion-pair superconducting gap operator,
identifying its true laptop bottleneck, applying exact reuse and parallelism,
and certifying that optimization at the final transition decision. A negative
result—showing that no useful structure survives the error bounds—would also be
publishable and would prevent misleading workstation-scale claims.

## Evidence boundary

`analyze.py` reads independently reviewed receipts and source-fact manifests,
checks their hashes, and reconstructs the tables above. Four regression tests
cover invalid cost inputs, Amdahl boundaries, the accepted Nb anchor, remaining
point counts, the temporal holdout, and finite material proxies. No solver,
native executable, saved scientific state, download, or external publication
was changed by this study.

