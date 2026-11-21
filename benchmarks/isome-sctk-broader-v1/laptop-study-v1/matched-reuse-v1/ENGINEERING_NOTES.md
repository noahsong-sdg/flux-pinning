# Implementation and control changes

21 November 2026. Private technical note.

## Repeated kernel allocation

Problem: the original scalar function rebuilds fixed phonon vectors at every iteration.
Array indexing, addition, and subtraction allocate new storage each time.
The same grid and spectrum produce the same fixed vectors within a solve.
In simple terms, the calculation repeatedly prepares ingredients that have not changed.

The candidate stores the minus and plus phonon vectors once as matrix columns.
It still computes the changing gap weights and Coulomb subtraction at every call.
It keeps the original dot arguments, reduction order, and final updates.

This is the smallest change that targets the measured repeated work.
Matrix multiplication could change the summation order.
A new compressed grid would change the numerical approximation.
Neither is required for this first test.
The cache adds retained memory, so total memory must still be measured.

## Package dependency error

The first integration test failed before a kernel call.
The loader requested SHA from inside the IsoME module.
Julia checks that request against IsoME's declared dependencies.
The pinned package does not declare SHA.

In simple terms, the loader asked the wrong package to supply a tool.
The entry point had already loaded that tool.
The fix uses `Main.SHA.sha256` from the entry point.
It does not change the pinned dependency manifest.
This is smaller than adding a dependency or changing the upstream package.

The failed log and copied inputs remain in `qualification-001`.
The reviewed retry passes 48 bitwise comparisons on the full 4 K grid.
This test also checks that the loader can execute in its actual package namespace.

## Nested cancellation risk

Independent review found a risk in the proposed outer controller.
Its child Python controller could start Julia in another process group.
An outer hard kill could bypass Python cleanup and leave Julia running.
This risk was found before a material run used that design.

In simple terms, two controllers could disagree about which process they owned.
The fix removes the outer child controller.
The same Python process calls the reviewed arm controller and directly owns Julia.
Each copied arm controller uses a tighter 1,200-second deadline.
The original physical solver and its point limits stay unchanged.

This removes an ownership layer instead of adding a recursive kill mechanism.
A harmless-worker regression sends SIGTERM to the controller.
It checks that the worker is absent or a zombie and that the failed receipt remains.
The existing direct-worker timeout tests remain applicable.

## Saved-input identity

The first paired reader excluded different filesystem paths before comparing arguments.
It did not first bind the actual parser paths to the recorded command.
Thus equal numerical summaries alone could hide an incorrect input path.

In simple terms, the reader checked the numbers but did not fully check their source.
The fix joins each parser and solver input path to its recorded command and package.
Only then does it exclude package-specific paths from the numerical comparison.
It also checks the cached source, generated function, and runtime variant.

This retains portable saved-data checks without trusting arbitrary path differences.
Negative fixtures change the command path, actual input path, variant, scalar, and iteration rows.
Each corrupted fixture must fail.
Fixture runtime records are synthetic and are not reported as new physical runs.

## Combined output accounting

The inner controller originally polled only its own arm directory.
It could omit the input copies and the previous arm's output from the shared cap.
The copied controllers now pass their common parent directory to the existing output checks.
The 64 MiB threshold and polling method stay unchanged.

In simple terms, both calculations now count their files against the same allowance.
This uses the existing monitor rather than adding a second monitor.
A sparse-file regression puts excessive logical bytes outside the current arm.
It verifies that the controller rejects launch and preserves a failed receipt.
The polled threshold remains a stop control, not an operating-system filesystem quota.
