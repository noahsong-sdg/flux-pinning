# Independent fresh-depot installation preflight

GO for one bounded dependency-installation and package-load test. No installation or Julia code was run by this reviewer. This decision does not approve a material simulation or a current-upstream migration.

The controller verifies the original pinned environment, refuses an existing output root, copies the relative environment/vendor layout, and creates an empty depot. It sets a single explicit `JULIA_DEPOT_PATH`, `JULIA_LOAD_PATH=@:@stdlib`, no startup/history file, disabled compiled modules and automatic precompilation, and one Julia/BLAS thread. The relative IsoME manifest path resolves to the copied vendor tree. No host package depot is appended.

The Julia entrypoint checks the depot is empty before `Pkg.instantiate`, loads IsoME, then checks its real loaded source path. It also checks Julia 1.10.10, thread counts, and dependency source directories. The actual Julia 1.10.10 stdlib implementation was inspected: `Pkg.API.PackageInfo.source` is a String (API.jl lines 30–42); `package_info` fills it from `Operations.source_path` (lines 64–81). `source_path` returns the runtime stdlib directory for stdlib dependencies (Operations.jl lines 49–54). Thus this assertion does not require the nonexistent `is_stdlib` field and does not incorrectly demand stdlibs in the fresh depot. Pkg's own manifest/installation validation remains responsible for pinned dependency trees; directory existence alone is not an independent full dependency hash audit.

The Python owner uses the continuous sleep-inclusive clock and a direct process group. WNOWAIT retains the leader until the qualified cleanup/reap path. Deadline, 2 GiB logical-output threshold, and 2 GiB free-space reserve are polled during execution and checked again before acceptance. Source hashes are checked before and after. SIGINT/SIGTERM produce a failed receipt through cleanup. Partial downloads remain in the unique failed output directory. These controls are polled limits, not a filesystem quota or an operating-system hard deadline including all finalization tails.

## Independent checks

- `python3 -B -m unittest discover -s . -p test_install.py -v`: all three tests passed in 0.012 seconds. They cover environment isolation, deadline/disk/free-space rejection, and preserved stale output.
- Python AST checks for both Python files: passed.
- Actual harmless fake-worker SIGTERM check: the install controller returned failure, retained its failed receipt with the cancellation reason, and cleaned its directly owned worker. No live worker remained. This used a temporary Python executable, not Julia or a network install.
- Read the controller, Julia entrypoint, frozen plan, tests, relative manifest entry, and relevant installed Julia 1.10.10 Pkg source.

No blocker was found for the stated test. Acceptance must still wait for the real install/load receipt, observed isolated depot/load paths, unchanged source hashes, resource/cleanup records, and independent saved-result review. The Julia runtime and host are reused. Loading IsoME does not prove that every optional lazy artifact or every scientific mode works. This is a fresh dependency-depot test, not a clean machine or clean runtime test.

## Reviewed bytes

- `PLAN.md`: `21686b5aa4e6945c01286d91ba54cca6fc0ffafa48ef0b60c88cb15fe2a9f0b8`.
- `run_install.py`: `d923893b0e7338316227379d697eb0962fa200b34bb22b2f2c2d2061aa4f1fdb`.
- `install.jl`: `41057e63a1004e8013b34cba54042faa91da535eb7a7fdab0cfd05c54ee269d8`.
- `test_install.py`: `993a2982336452f3d69304a374e5cce388182a9573ad9991651d5c40c8f2f0a0`.
