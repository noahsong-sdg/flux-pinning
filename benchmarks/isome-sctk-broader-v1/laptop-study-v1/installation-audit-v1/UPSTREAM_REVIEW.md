# Independent upstream source review

The inspected snapshot declares IsoME **2.0.0** in [Project.toml](upstream/Project.toml:3). The supplied upstream identity is commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`. This review inspected the local snapshot; it did not independently fetch the commit, install dependencies, or run Julia.

## Scalar path and cache opportunity

The current imaginary-axis solver builds the Matsubara grid, selects sparse or uniform sampling, and computes `lambdai` once per temperature: [TcSearch.jl](upstream/src/TcSearch.jl:31), lines 31–66. With `include_Weep=0` and `cDOS_flag=1`, each nonlinear iteration calls the scalar Coulomb kernel at [line 217](upstream/src/TcSearch.jl:217).

That kernel still constructs two indexed coupling vectors, their difference and sum, and a Coulomb-subtracted vector on every call: [EliashbergEq.jl](upstream/src/EliashbergEq.jl:268), lines 268–290. Its normalizations and final Z/gap updates are at lines 273–280 and 306–313. A comment-insensitive Python comparison confirmed that these uniform-grid initialization, loop, and final-update statements match the vendored 1.0.4 method. The sparse interpolation branch differs: current lines 296–297 index the sampled frequencies; the old source filtered nonzero values. The local cache is explicitly restricted to uniform sampling and does not cover that branch.

The local [cached kernel](../exact-reuse-v1/cached_kernel.jl:12), lines 12–27, retains the coupling sum/difference columns once per temperature. Lines 30–49 retain per-call gap normalization, dynamic Coulomb subtraction, and the same dot-product argument order. Thus the inspected current scalar path still contains the repeated work targeted by this cache. This is static evidence of an optimization opportunity, not a measured current-version speedup or a proof of bitwise compatibility.

## Compatibility boundaries

The existing adapter and generated solver are **not drop-in compatible** with this upstream snapshot.

- Current [InputParser!](upstream/src/ReadIn.jl:21) mutates its input and returns three values at lines 181–183. The vendored worker calls `checkInput` and `InputParser`, then unpacks four values. Its material tuple has ten entries; current `matval` has nine. Current validation is `checkInput!` at [line 329](upstream/src/ReadIn.jl:329).
- Current console state is typed: the scalar table is accessed through `console.cDOS` at [TcSearch line 29](upstream/src/TcSearch.jl:29). The old copied solver expects dictionary table fields.
- The [local loader](../matched-reuse-v1/load_solver.jl:3), lines 3–18, pins the old TcSearch hash, extracts old lines 24–336, and applies three exact edits. Its refusal on a different source is correct. Do not weaken that boundary or relabel its generated body as v2.
- Current defaults differ from the tested physical contract. [IsoME.jl](upstream/src/IsoME.jl:112), lines 112–128, sets cutoff 7000, convergence 1e-4, minimum gap 0.1, 5000 iterations, minimum iterations 10, and search tolerance 1 K. The local contract explicitly uses cutoff 9000, convergence 1e-5, gap 0.01, and 100000 iterations. The old solver hardcoded minimum iterations 15. A migration must preserve these choices explicitly and retain the external nine-point bisection.
- Unset floating fields now use NaN, and `shiftcut` was removed; [CHANGELOG.md](upstream/CHANGELOG.md:5), lines 5–22. Existing old-worker sentinel serialization cannot be assumed to represent the current argument schema.
- Current optional spectrum rescaling is called before coupling conversion: [ReadIn lines 127–132](upstream/src/ReadIn.jl:127). It is off when `a2f_Nef` is NaN, [lines 398–399](upstream/src/ReadIn.jl:398). Keep it off for the frozen unscaled spectrum. Current bare-mu conversion uses the effective cutoff in [lines 904–933](upstream/src/ReadIn.jl:904); numerical equality of converted inputs needs an actual parser check before a migrated solve.

## Novelty and performance claims

Current upstream already avoids the old per-iteration gap copy: [TcSearch lines 142–150](upstream/src/TcSearch.jl:142). It also uses table-specific output helpers at lines 248–254. These are material baseline differences. The measured local speedups apply to the pinned 1.0.4 implementation and the qualified local harness. They cannot be presented as speedups over current 2.0.0.

The persistent-process change amortizes startup and compilation in the local controller. Current upstream exposes callable solver functions, including [solve_eliashberg](upstream/src/TcSearch.jl:23) and [EliashbergSolver](upstream/src/TcSearch.jl:594). Repeated calls in one Julia process are therefore not, by themselves, a new physical or mathematical method. The local contribution is tested state isolation, exact-result checks, source provenance, and bounded process control for this workflow.

The inspected scalar method does not implement the local sum/difference-column cache. This observation is limited to this pinned path. It is not a global prior-art search or proof of publication novelty. No performance result, clean-install success, v2 numerical reproduction, experimental Tc validation, or resolved Nb interaction attribution follows from this source review.

## Source identities checked

| Local snapshot file | SHA256 |
| --- | --- |
| src/EliashbergEq.jl | `d0c7c7ff94b2e946f6e141d8273b5b7a714d99dcd81430c37604439d21a80f5a` |
| src/TcSearch.jl | `0289c2a8ae392455eb7e3a759773acc3e7bc79fc72be98954b3601dfc4e371d7` |
| src/ReadIn.jl | `9690944047007384a708d477b5dd53217a8715661e6f799f92719e5aeddef74f` |
| src/IsoME.jl | `1b8e787fa686b382607a7935bdb6dd5b284b2da31708f32fc8b1071b40bbb38f` |
| Project.toml | `fb52b181e34cc50d663d175671b7f2304765614c91dc4d861317e6d3e190c319` |

Required next gate for a current-version claim: a separately pinned adapter, explicit parameter/parser equivalence, full-vector uniform-kernel comparison, and a matched current-version bracket. That is future work; the completed old-version evidence remains valid within its recorded scope.

## Snapshot serialization correction

The initial local snapshots contained one extra final newline. The parent corrected that serialization before execution. This reviewer independently recomputed Git blob SHA1, byte length, and recorded SHA256 for all eight final snapshots against [UPSTREAM_BLOBS.json](UPSTREAM_BLOBS.json) and [UPSTREAM_ORIGINS.json](UPSTREAM_ORIGINS.json). All passed. Source line content and this review's execution-path conclusions are unchanged. This checks local bytes against the retained connector metadata; it is not a second independent remote fetch.
