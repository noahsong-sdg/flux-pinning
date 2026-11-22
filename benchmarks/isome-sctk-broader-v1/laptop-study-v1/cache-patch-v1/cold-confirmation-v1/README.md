# Generated cold-state confirmation

This separate test preserves the completed first qualification.
Every production source file is byte-identical to that candidate.
The added test uses a fixed generated spectrum of amplitude 0.5 at 2 K and 3 K.
It requires cold convergence, a finite gap above the threshold, and no hot termination.
It compares exact scalar bits and nonempty iteration rows.
It does not calculate a physical material temperature or a Tc bracket.

`scalar-cache-with-cold.patch` is the complete seven-file patch against pinned
IsoME commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
It includes the production change and both generated regression files.
Its source change is the same as `../scalar-cache.patch`; its tests are extended.
Neither artifact has been submitted upstream.

Apply it once to a clean pinned checkout with installed dependencies:

```sh
git apply --check /absolute/path/to/scalar-cache-with-cold.patch
git apply /absolute/path/to/scalar-cache-with-cold.patch
JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 julia --startup-file=no --compiled-modules=no --project=. test/scalar_cache.jl
JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 julia --startup-file=no --compiled-modules=no --project=. test/scalar_cache_cold.jl
```

These commands test generated inputs. They do not run the full upstream physical suite.
The local bounded harness also compares against the original pinned solver function.
Its saved command and resources are in `test-001/supervisor/HOST.json`.
The public test files do not use that private baseline path or the Nb data.
The full integrated Nb pair, broader upstream suite and second host remain release gates.
