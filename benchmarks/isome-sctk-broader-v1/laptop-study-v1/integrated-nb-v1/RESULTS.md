# Native opt-in cache: Nb result

This private test is complete. Independent review is recorded in RESULT_REVIEW.md.
Use short technical sentences. This report follows the requested STE writing style.
It has not had a certified ASD-STE100 vocabulary audit.

## Objective and result

Test the cache through the native IsoME solver entry point.
Keep the physical input, arithmetic, stopping rules and temperature search unchanged.
Both arms call the same patched `IsoME.solve_eliashberg` function.
The first arm sets `cache_scalar_phonons=false`. The second sets it to `true`.
Neither arm loads the old generated solver method.

The public saved-data reader accepts both arms.
All nine point records equal each other and the pinned historical audit exactly.
This includes retained scalar bits, iteration counts and hashes of the printed rows.
The operational transition bracket is **15.4375–15.53125 K**.
Its width is 0.09375 K. This width is search resolution, not experimental uncertainty.
The known reference was specified before the run. This is not a blinded prediction.

| Temperature (K) | Iterations in each arm |
| --- | ---: |
| 4 | 43 |
| 16 | 621 |
| 10 | 58 |
| 13 | 107 |
| 14.5 | 231 |
| 15.25 | 699 |
| 15.625 | 2497 |
| 15.4375 | 1727 |
| 15.53125 | 80134 |

The final point uses the native small-gap termination rule.
A NaN sentinel is valid only with the exact native message and scalar encoding.
An arbitrary failure cannot become a valid temperature score.
Full nonlinear state vectors were not retained.
A separate fresh qualification checks 144 full kernel-vector cases bitwise.
It also checks three fresh parser contexts. All passed before this pair.

## Why this test was needed

The earlier fast routine used a generated solver method.
That test did not prove correct routing through the new public input option.
In simple terms, the fast calculation worked through a separate door.
This test uses the normal solver door for both settings.

The original kernel repeats temperature-dependent phonon arithmetic at each iteration.
These terms stay fixed within a solve. The cache retains those terms once.
This removes repeated work without changing the model or iteration order.
The patch is opt-in because its two dense matrices use about 16*n^2 bytes.
The frequency vector needs additional storage.
The default path keeps the old equation. Unsupported explicit requests fail.
This narrow change preserves arithmetic and avoids a new solver or automatic fallback.

The reader follows the actual execution path.
It checks the literal solver source, loaded module and public flag at all 18 points.
It requires whole-run completion and matching arm receipts.
It rejects stale bindings, missing flags, integer flags and incomplete parent receipts.
The controller alone can use a pre-completion qualification check internally.
That internal check is not evidence of whole-study completion.

## Fixed physical and numerical inputs

IsoME base commit: `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
The integrated production files equal the independently reviewed patch candidate.
SOURCES.json pins 37 executable and evidence dependencies.

Use the unscaled Nb spectral input. Its SHA256 is
`c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3`.
Use the isotropic constant-DOS model with scalar Coulomb interaction.
Bare mu is 0.3. The electronic scale is 10000 meV. The cutoff is 9000 meV.
The native parser gives lambda 1.3107938123955334 and muME 0.2908080928150608.
The BCS initial gap is 2.3046127450453913 meV.
Every temperature starts from a fresh parser and native BCS state.
No temperature continues the previous nonlinear state.

Keep the native 100-point spectral processing and mixing floor of 0.6.
Use a 0.01 meV gap threshold and 1e-5 relative iteration setting.
Keep 100000 maximum iterations, 15 minimum iterations and a 10-step Coulomb ramp.
The sparse-grid threshold stays at 2 K.
Start at 4 and 16 K. Use seven bisections.
These settings repeat the known numerical task. They do not certify spectral normalization.

## Time, memory and storage

The machine has an Apple M5, 32 GiB RAM and macOS 26.6.2 arm64.
Julia is 1.10.10, with one Julia thread and one BLAS thread.
The run reuses a copied dependency store on the same Mac.
Power was connected before the pair. Normal desktop activity was not controlled.
No application was closed for this study.

| Arm or phase | Elapsed seconds | Peak sampled descendant RSS (GiB) |
| --- | ---: | ---: |
| Fresh qualification, outer | 36.168 | 2.222 |
| Uncached arm | 425.412 | 2.118 |
| Cached arm | 101.094 | 2.391 |
| Full pair, outer | 526.655 | 2.411 |

The observed arm time ratio is 4.208.
The cached arm used about 0.273 GiB more sampled peak memory.
This is one uncached-first pair. It is not a repeated performance experiment.
Do not generalize this ratio to other materials, grid sizes or computers.
Sampled RSS can miss brief peaks. There were no monitoring errors.
Both phases returned zero. The supervisor verified cleanup.
The arm receipts record no live process-group members after exit.

The two outer numerical phases total 562.822 seconds.
Do not add the nested arm times to this total.
The limits stayed at 180 s for qualification, 2400 s for the pair,
1200 s per arm and 420 s per point. Both phases stayed within their limits.
Memory remained advisory. Output stayed below 64 MiB with a 1 GiB disk reserve.

Retain all 102 raw files, which total 19,563,046 bytes.
The lossless saved-output.tar.gz archive is 991,979 bytes.
Every archive member was checked against its retained original.
SAVED_OUTPUT.json records file lengths, file hashes and the archive hash.
The raw files remain local under results/. They are excluded from Git.
No unique result or failed file was deleted.

## Checks and limits

Run `python3 -E -B -S -m unittest discover -v`: eight reader tests passed.
Four Python syntax checks passed. All 37 source pins passed.
Candidate vendor bytes equal the reviewed patch bytes.
Run the public reader with the exact command in README.md: passed.
It requires the complete qualification and pair records plus the historical audit.

The package build passed with `python -m build --no-isolation`.
This check used a separate copy of tracked package source verified against HEAD.
It did not change the user's dirty working files.
`python -m mypy src` failed on the existing missing `metadata` type annotation
in src/flux_pinning/environment.py at line 17.
This study does not claim that repository type checking passes.
Exact commands, scope and logs are in final-checks/.
The staged whitespace check reports preserved vendor whitespace and frozen runner blank lines.
Its output is in final-checks/whitespace.log. These bytes were not changed after qualification.

This result qualifies the integrated cache on one known scalar Nb task.
It does not establish experimental Tc accuracy, physical novelty, agent benefit,
a second-host result or full upstream test coverage.
It does not complete the paused six-material native programme.
Input redistribution rights remain unverified. Nothing was submitted or published.

## Next gate

Test the released physical suite on the unmodified pinned source first.
Then compare the patched default with the same public inputs and runtime.
Keep a released-baseline failure separate from a patch regression.
The metadata audit lists 7,496,346 bytes of public physical input files.
No payload was downloaded and no suite case was run in this study.
Prepare a bounded capacity plan before that work.
See UPSTREAM_SUITE_NEXT.md. A fresh second host remains a separate release gate.
