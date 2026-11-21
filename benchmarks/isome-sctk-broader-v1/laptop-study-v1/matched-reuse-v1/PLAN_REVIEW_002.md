# Independent revised integration preflight

21 November 2026. **PASS for one revised 180-second 4 K kernel qualification attempt.**
The separate paired material run remains pending its saved qualification and final orchestration review.
No Julia kernel or material solver was executed in this review.

## Checked revisions

The sealed `SOURCES.json` SHA256 is `f6f0ce16ec4924d5c5364a0e881389a343c6b6ae8827417f6a7651cc6fb3756e`.
All ten pins passed independent checks, and the three Python files passed AST syntax checks.
Independent command `python3 -B -m unittest discover -v -p 'test_pair.py'` passed seven tests in 0.863 seconds.
These use saved scalar fixtures and a harmless fake child, not a material solver.

The original loader tried to load SHA inside IsoME without a declared dependency.
The revised loader calls `Main.SHA.sha256`, using the SHA module already loaded by the entry or qualifier.
This fixes the namespace boundary without changing dependencies, numerical equations, or the three solver substitutions.
The failed first qualification and its prior sources remain separate evidence.

The qualify phase still supervises Julia directly and requires 48 complete-vector bit matches at 4 K.
It changes neither the kernel gate nor its resource bounds.

The proposed benchmark now loads each copied controller in the current process.
Each controller directly owns its Julia group through the qualified helper.
This removes the nested Python process group that could leave Julia alive after an outer kill.
The cancellation regression sends actual SIGTERM, verifies a failed receipt, and checks the fake worker is absent or exited.
Both copied controllers receive exactly four identical 2400-to-1200 budget substitutions, with updated manifests.
The reference controller, worker, and native source files remain unchanged in their original locations.

The paired reader now binds runtime variant, loader, cache, and literal generated-source identities.
Its regressions reject stale variants, wrong recorded command input paths, changed scalars, and changed printed iteration trajectories.
The generated-source comparison independently applies the same three substitutions to the pinned native body.

## Remaining material-only gates

The actual parsed and post-solve path fields still need binding before path normalization.
Checking recorded command arguments alone does not check `a2f_file` and `outdir` in parser, solver, and post-solve arguments.
The saved-pair fixture currently retains historical raw paths while assigning new command paths.
The reader accepts that fixture because it removes those fields from numerical comparison.
Join each saved path to that point's recorded command before excluding the expected arm-specific paths.

Also check the combined output threshold during an in-process arm.
The copied controller currently polls its own output directory; it does not count the prepared study and completed other arm.
The outer runner checks the combined tree after the arms, rather than during those inner polls.
This does not affect direct qualification, whose helper already polls the complete qualification tree.
Resolve the prospective combined-threshold contract before material approval.

These findings do not block the requested direct-child 4 K qualification.
Do not launch the paired material benchmark on this receipt alone.
Review the saved 48-case result and the final material-only corrections separately.

Reviewed loader SHA256: `c27ca524f5c6ed35d7e203ed8b961c97653a9ad4076bd859e18b3844f7a315cf`.
Reviewed runner SHA256: `5522f720277626121c6826eadafb1239846d092c6e27a078f0c66b1f09534dd9`.
