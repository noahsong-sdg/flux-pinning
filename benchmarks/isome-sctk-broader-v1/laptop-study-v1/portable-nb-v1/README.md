# Portable Nb workflow check

This private package tests one known niobium calculation on the same Mac.
It does not predict a new material or validate an experimental temperature.
Read [the workflow plan](WORKFLOW_PLAN.md) and [the limits](PLAN.md) first.
The six-material native study stays paused.

## Files and requirements

`bundle.py` copies 40 pinned files. Their total size is 493,901 bytes.
It copies the checked interface, the solver, the input, and two small helpers.
It does not copy old results, Julia, or the Julia dependency store.
`FILES.json` fixes each file's size and SHA-256 hash.

Use Python 3.11 or later for these standard-library scripts.
This does not change the older project's Python 3.11-only package requirement.
The qualified Julia version is 1.10.10. Its packages must already be installed.
The local test uses a verified copy of an existing dependency store.
`DEPENDENCY_COPY.json` records that copy. It is not a fresh-install test.
No package download is part of the numerical test.

The input and historical index retain their original bytes.
Some historical paths refer to files outside this bundle.
These paths record history; the solver does not use them.
Input redistribution rights remain unverified. Do not publish this package yet.

## Offline commands

Run these commands from this directory:

```sh
python3 -E -B -S -m unittest test_bundle.py
python3 -E -B -S bundle.py build /Users/noahs/omega/nb-portable-check-v1
python3 -E -B -S bundle.py verify /Users/noahs/omega/nb-portable-check-v1
python3 -E -B -S /Users/noahs/omega/nb-portable-check-v1/decision-contract-v1/tc.py validate
```

The build target must not exist. A failed target is kept for inspection.
Do not overwrite it or change saved receipts to use a new path.
Use a fresh qualification at the new path before a material run.
The registered execution record gives the exact supervised numerical commands.
Always set `PYTHONDONTWRITEBYTECODE=1` for the full Python process tree.
A parent `-B` option does not apply to a Python child started by the interface.

## What the result means

The calculation uses an isotropic model with a constant electronic density of states.
It takes a public electron–phonon spectrum and an assumed Coulomb parameter.
It does not run DFT or DFPT. It does not calculate the interactions from atomic positions.
The original and cached routines implement the same pinned physical model.

Each arm uses nine temperature points. Every point has a fresh BCS initial state.
The reported bracket uses a finite gap threshold of 0.01 meV.
Its width is 0.09375 K. It is an operational numerical bracket.
It is not an experimental uncertainty interval.

The interface reports whether the full bracket is above or below a selected temperature.
If the bracket crosses or touches that temperature, it reports unresolved.
The fixed thresholds are 12 K, 15.5 K, and 16 K.
A direct reading of the same saved outputs must give the same decisions.
That agreement checks interface consistency. It does not measure agent benefit.

A pass establishes same-Mac source relocation and repeatability for this known task.
It does not establish a clean installation, a second host, new physical accuracy,
or a general speed gain. Full nonlinear vectors are not retained.
Kernel vectors are checked separately. Saved scalar bits and iteration rows are checked.

## Registered numerical commands

These commands are for this bounded local test. They are not instructions to
start an unrestricted batch. Run qualification once. Have a separate reviewer
check its saved files before the benchmark command. Do not retry a failed run.

```sh
python3 -E -B -S supervise.py qualify \
  --bundle /Users/noahs/omega/nb-portable-check-v1 \
  --output /Users/noahs/omega/nb-portable-results-v1 \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
python3 -E -B -S supervise.py benchmark \
  --bundle /Users/noahs/omega/nb-portable-check-v1 \
  --output /Users/noahs/omega/nb-portable-results-v1 \
  --julia /Users/noahs/.local/share/flux-pinning/native-runtime-v1/runtime/julia-1.10.10/bin/julia \
  --depot /Users/noahs/omega/nb-portable-check-v1-depot
```

The outer supervisor allows 180 seconds for qualification and 2400 seconds
for the pair. It reserves cleanup time within each limit.
It checks the aggregate output size against 64 MiB and keeps 1 GiB free.
Memory samples are advisory. They do not stop a calculation.
A forced parent stop cannot certify detached-child cleanup. It is a failed run.
The full numerical commands run inside the phase clock. Small helper imports
and final receipt writes are outside that interval. See the supervision review.
