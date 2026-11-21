# Independent integration preflight

21 November 2026. **PASS for the single 180-second 4 K kernel qualification only.**
**HOLD for the separate paired material run.** No numerical test was executed during this review.

## Verified preflight

The ten initial source pins matched `SOURCES.json` SHA256 `54677c6651f0c9cf0fde954d5d6be56f6d869aa0a4f9ba93bbb0afc2f3e10845`.
The three Python files passed AST syntax checks.
An independent text check verified the native source hash, exact 313-line function boundary, and three unique replacement anchors.

The loader creates a separately named function inside IsoME.
Its only substitutions are the function name, guarded cache construction, and constant-DOS scalar function call.
It does not replace the original function or edit the vendored source.
The model guard rejects sparse sampling and other DOS or interaction branches.
The generated body is retained for later inspection.

The qualification loads this transformed definition but does not execute a nonlinear solve.
It compares both full response vectors at 4 K across four shapes, four ramp weights, and three mu values.
It requires finite outputs and equal UInt64 representations in all 48 cases.
Julia version, module path, and thread counts are checked before qualification.
The larger grid and retained cache size are saved.

The qualify phase directly supervises Julia through the reviewed owned-process helper.
Its 180-second checked budget, polled output threshold, failed receipt, and advisory RSS policy are consistent with the narrow request.
This direct-child path does not have the nested process-group issue below.

## Paired material blockers

The proposed benchmark phase supervises a Python reference runner in one process group.
That reference runner starts Julia in a separate session and process group.
The outer helper kills only its owned group at the 1,200-second arm deadline.
Its SIGKILL bypasses the Python runner's cancellation handler and can leave the separate Julia group alive.
Outer cancellation can enter the same path.
Before material approval, the versioned orchestration must demonstrate cleanup of the nested owned family on timeout and cancellation.
Do not change the frozen helper or reference in place.

The paired reader must also bind cached runtime variant, loader, cache, and generated-source identities.
The initial reader does not yet perform those additional joins.
Before removing `a2f_file` from paired comparisons, validate each path against that arm's own pinned spectrum.
Removing arbitrary path fields alone is not evidence that both solvers consumed the intended input.
The author is preparing the narrow reader correction and regressions separately.

Original-first and cached-second order is prospective and explicit.
Any eventual timing claim must retain that order limitation, cache construction, compilation, preparation, and reader costs.
The current review authorizes no material launch, speedup claim, or changed acceptance criterion.
After the 4 K result, review its saved comparisons and the revised material orchestration before a separate GO.

Initial identities:

- `load_solver.jl`: `6ec5f845448f4bf984a64fb9220f6bf479aabf469a2d3bf67f2104293a4a40a8`.
- `qualify_integration.jl`: `fbc75ae36d4f5ed910a8e18920ef766c420e6ba686017bb8e94b0449805bf7eb`.
- `run.py`: `61952a77c0f7d2f27e4804f3df01f5990fdeec9530ceadd1b0d65e1167e2594e`.
