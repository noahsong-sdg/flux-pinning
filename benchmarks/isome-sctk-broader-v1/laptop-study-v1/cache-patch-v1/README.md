# Private IsoME scalar cache patch

This candidate adds an opt-in cache to pinned IsoME 2.0.0 commit
`9a203166ac1f65973545c58b10f42a86d5cd46ad`.
It is not published or submitted upstream.

## Problem and change

The constant-DOS scalar kernel rebuilds phonon-weight arrays at every gap iteration.
Those weights depend on temperature and frequency indices. They do not depend on the gap.
In simple terms, the solver repeatedly prepares the same table.
The patch prepares that table once within each temperature solve.
It keeps the gap-dependent work, dot-product order, and Coulomb ramp unchanged.
The cached implementation is the previously qualified algorithm, with module names adapted.

Use `arguments(..., cache_scalar_phonons=true)` to request it.
The default is false. Old keyword calls remain on the original kernel path.
A cache needs about `16*n^2` bytes for its two retained Float64 matrices,
plus a frequency vector. Lower temporary allocation does not mean lower peak memory.
Opt-in behavior avoids an unrequested increase in memory use.
This is preferable here to a default change or an unqualified algorithm replacement.

Explicit requests require constant DOS, scalar Coulomb and uniform sampling.
Unsupported requests raise an error. There is no automatic fallback.
The real-axis entry point also rejects the option.
The cache is local to a solve. It is not stored in mutable input or reused at another temperature.
Adding an input field does not promise compatibility with old binary serialization
or positional constructors. This candidate tests the public keyword interface.

## Files and commands

`scalar-cache.patch` changes four source files and adds regression coverage through two test files.
The production change is 64 added lines and one removed line.
The MIT source license is kept. Generated test inputs need no Nb spectrum file.
The private local harness also checks the default against the pinned original solver.
The upstream regression file itself has no private input or checkout dependency.

For a local rebuild, copy the preparation files into a new sibling directory
under `laptop-study-v1`. Exclude `vendor`, `env`, and `test-001`.
The builder reads the pinned sibling `current-scalar-v1`. It is a local
preparation tool; the generated patch and its regression are self-contained.
Run from that new sibling directory:

```sh
python3 -E -B -S build_patch.py
```

The existing candidate is retained as evidence. Do not delete or overwrite it.
Apply the patch to a clean checkout of the pinned IsoME commit:

```sh
git apply --check /absolute/path/to/scalar-cache.patch
git apply /absolute/path/to/scalar-cache.patch
julia --project=. test/scalar_cache.jl
```

The appended test is also included by the normal upstream test entry point.
The full released physical suite was not run as part of this bounded task.
It uses additional Nb data and several approximation modes.
A pass of the generated regression does not establish a new physical Tc result.

The local `run_tests.py` uses the existing reviewed supervisor and exact source pins.
It is a one-shot 180-second batch, with cleanup reserve, 64 MiB output limit,
1 GiB free-disk reserve, and advisory memory samples. It does not change the study's physics.
A second host remains unavailable in the connected inventory.
Read PLAN.md and the saved reviews before any further execution.


## Cold-state addition

The first native test covered hot termination. A separate generated cold-state check now passed.
Its production files are unchanged. The complete artifact with both generated tests is
[cold-confirmation-v1/scalar-cache-with-cold.patch](cold-confirmation-v1/scalar-cache-with-cold.patch).
Use that artifact for the next review. Do not apply both patch versions.
Read [the cold confirmation](cold-confirmation-v1/RESULTS.md).
