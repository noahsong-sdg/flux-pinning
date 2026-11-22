# Prospective private Nb portability check

Status: offline packaging candidate. No Julia or material run has occurred in this task. Root and independent preflight approval are required before numerical execution.

The current scalar runner already resolves its reader, Julia driver, input and vendor relative to its own file. Its two Python helper modules are sibling paths; the Julia manifest uses `../vendor/IsoME`. The portability gap is packaging and fresh evidence, rather than a physics defect. Copying the exact existing closure preserves these relationships and avoids changing qualified code or rewriting receipt paths.

`FILES.json` freezes 40 files, 493,901 payload bytes: the unchanged current-scalar SOURCES manifest and all its entries, the tiny decision-contract pinned pack, and the historical INPUTS index. The helper calls used are run_reference.clock/sample_descendants and portable-kernel.disk_bytes/stop_owned; these use stdlib and OS utilities, not the helpers' dormant historical main paths. The vendor license is included. The Nb file is unambiguously named `current-scalar-v1/inputs/nb-a2f-mev.dat`, SHA c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3. Redistribution rights for the scientific input have not been independently certified: private local test only, no publication.

`nb.json` provenance and `isome-reference/INPUTS.json` retain historical text, including references to unbundled older checkout files/vendor. These are documentary provenance pointers, not portable execution dependencies, and are not claimed as complete bundled historical evidence. Do not copy old results, a depot, Julia, VM images, or old vendor trees into the bundle.

## Gates and limits

Build with the selected Python 3.11+ stdlib interpreter. The builder verifies every source hash before copying, copies to an exclusive directory outside the source layout, and verifies source and destination afterward. It rejects stale/missing dependencies, symlinks and extra bundle files. A failed partial bundle remains for diagnosis; there is no overwrite/retry fallback. Total bundle <=8 MiB; initial disk admission includes the bundle plus 64 MiB output reserve above a 1 GiB floor.

Root separately prepares `/Users/noahs/omega/nb-portable-check-v1-depot`, a filesystem COW copy of the already installed external dependency depot, with bounded hash comparison in `DEPENDENCY_COPY.json`. This is a reused dependency environment on the same Mac, not a clean-host installation or dependency download test. No install/instantiate or network access is part of the run. External Julia must be 1.10.10. Existing runner sets offline package mode and Julia/BLAS one thread, and the driver verifies its loaded IsoME path is this bundle's vendor. Static path closure and fresh runtime records are evidence of relocation; they do not prove OS-enforced denial of access to the research checkout.

Use fresh result directories OUTSIDE the immutable bundle. Root must impose complete sleep-inclusive outer bounds: one qualification <=180 s, then, only after independently approved saved qualification, one original/cached pair <=2400 s. No retries. Preserve partial/failure receipts. Total new numerical programme <=2580 s; root separately records bounded packaging/depot-copy engineering. Output <=64 MiB aggregate, disk floor >=1 GiB, memory advisory. Existing per-arm1200/per-point420 and all source, numerical and cleanup rules remain unchanged. No new threshold/profile/mu settings. Root must account for external cancellation/reaping within the whole cap using the existing qualified owned-process supervisor, not merely a shell time command. No new runner is introduced, so its existing cancellation tests remain applicable.

## Exact commands for root (not executed here)

Set `PY` to the selected Python, `JULIA` to the existing Julia1.10.10 executable. `B=/Users/noahs/omega/nb-portable-check-v1`, `D=/Users/noahs/omega/nb-portable-check-v1-depot`, `O=/Users/noahs/omega/nb-portable-results-v1`. Root must retain exact executable identities and DEPENDENCY_COPY proof before numerical GO.

```sh
"$PY" -E -B -S bundle.py build "$B"
"$PY" -E -B -S bundle.py verify "$B"
"$PY" -E -B -S "$B/decision-contract-v1/tc.py" validate
# Root-owned whole180s supervised command:
"$PY" -E -B -S "$B/current-scalar-v1/run.py" --phase qualify --julia "$JULIA" --depot "$D" --output "$O/qualification-001"
# Saved qualification reader gate; no solver:
"$PY" -E -B -S -c 'import importlib.util,sys; from pathlib import Path; p=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("r",p); r=importlib.util.module_from_spec(s); s.loader.exec_module(r); print(r.qualification(Path(sys.argv[2])))' "$B/current-scalar-v1/read_results.py" "$O/qualification-001/qualify"
# After independent qualification PASS, root-owned whole2400s supervised command:
"$PY" -E -B -S "$B/current-scalar-v1/run.py" --phase benchmark --julia "$JULIA" --depot "$D" --output "$O/benchmark-001" --qualification "$O/qualification-001/qualify"
"$PY" -E -B -S "$B/decision-contract-v1/tc.py" assess --output "$O/benchmark-001" --qualification "$O/qualification-001/qualify" --threshold 12 --threshold 15.5 --threshold 16
```

Always supply the NEW qualification path; the old contract default points to an absent historical directory. Fresh outputs must record external bundle driver/vendor paths, correct Julia/BLAS threads, module hashes and PID; all original/cached records must pass the unchanged saved reader. Never patch old saved absolute paths. Threshold15.5 may be unresolved; report it honestly. This is a known-task workflow portability result, not new material accuracy, autonomous agent benefit, clean installation, or generalization.

Offline verification: seven packaging tests including actual clean `-E -B -S` bundled tc.validate, byte identity, stale schema/hash, missing helper, symlink/path escape and exclusive destination. No solver is invoked by those tests. Frozen source checks replace a project build/typecheck for this stdlib-only package; syntax is checked with ast.parse without bytecode writes.
