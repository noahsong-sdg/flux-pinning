# Integrated native Nb cache comparison

This private study checks the opt-in patch through its native solver entry point.
Both arms call `IsoME.solve_eliashberg`. The public input flag is false in the
original arm and true in the cached arm. No solver method is generated or loaded.
The copied production files equal the reviewed cache patch byte-for-byte.

Read PLAN.md before running. These are one-shot bounded phases, not an open-ended batch.
Use fresh result paths. Keep failed and partial files. Do not retry automatically.
The limits are qualification 180 s, pair 2400 s, arm 1200 s, point 420 s, aggregate 64 MiB,
free disk 1 GiB, and advisory memory. The existing reviewed supervisor is reused.

From this directory:

```sh
python3 -E -B -S -m unittest discover -v
python3 -E -B -S launch.py qualify \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
```

Obtain independent saved qualification review before this command:

```sh
python3 -E -B -S launch.py benchmark \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
python3 -E -B -S read_results.py results/benchmark-001 \
  --qualification results/qualification-001/qualify
```

The public reader requires accepted whole-run and arm receipts.
Its low-level pre-completion functions are used internally by the controller;
calling those alone is not a saved-study completion check.
The reader checks actual input flags at every point, literal source snapshots,
loaded module path, source pins, physics, termination, scalar bits and printed rows.
The final public check also requires exact equality with the known historical audit.

Physics and thresholds are unchanged from the previous registered Nb pair.
The input is the unscaled Nb spectrum. Bare mu is 0.3, electronic scale 10000 meV,
and cutoff 9000 meV. Every point starts from a fresh native BCS state.
The gap threshold is 0.01 meV, iteration setting 1e-5, cap 100000 and minimum 15.
There are nine temperature points per arm. The operational bracket width is 0.09375 K.
This is not an experimental uncertainty interval or a new physical accuracy test.
Full nonlinear vectors are not retained; full kernel vectors are checked separately.

The default-off cache avoids an unrequested increase in retained memory.
Its two dense matrices need about 16*n^2 bytes plus the frequency vector.
The dense constant-DOS scalar restriction and unsupported-mode errors stay unchanged.
No second host, dependency installation, full upstream physical suite, publication,
issue or PR is included. Input redistribution rights remain unverified.
SOURCES.json pins the executable dependencies. Reports and logs are separate evidence.

Read [the completed result](RESULTS.md) and [independent review](RESULT_REVIEW.md).
The saved archive and SAVED_OUTPUT.json preserve the full numerical evidence.
