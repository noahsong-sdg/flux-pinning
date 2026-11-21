# Portable exact-kernel check

This package checks numerical equivalence with synthetic interaction coefficients.
It does not calculate a material transition temperature.
It does not require a VM or retained material inputs.

## Requirements

Use Python 3.11 or later and GNU Fortran with OpenMP support.
Use macOS Accelerate or a Linux system BLAS library.
Linux support has not been tested in this qualification.
The tested compiler was GNU Fortran 16.2.0 on Apple silicon.
No Python packages need installation.

## Commands

Open a terminal in this directory.
Run the regression tests:

```sh
python3 -m unittest -v test_run.py
```

Run the numerical check:

```sh
python3 run.py --output result-001
```

Select a different GNU compiler if necessary:

```sh
python3 run.py --compiler gfortran-16 --output result-002
```

Use a new output directory for each attempt.
The runner rejects an existing directory.
Inspect `RESULT.json` and the build logs after each run.
A command failure remains a failure.

## Acceptance and limits

All four payloads must have identical bytes.
The fixture uses one serial worker and one, two, and four parallel workers.
It tests four contexts, blocks of one/eight/sixteen vectors, cache collisions, and short tiles.
It includes real pair, cache, tile, and full linear-action code.
Its slab coefficients and state modules are synthetic.

The default checked build/run budget is 180 seconds.
Source preflight and receipt writing sit outside the measured interval.
Cleanup has a separate bounded wait.
This is not an operating-system-enforced whole-process deadline.
The polled output stop threshold is below 64 MiB.
It reserves receipt space and is not a filesystem quota.
The runner stops its owned process group if a hard limit fails.
It records individual child high-water memory, including the compiler.
This is not a process-tree peak measurement.
The 512 MiB memory target is advisory.
The runner introduces no pressure, headroom, or memory termination gate.
Run it as a standalone qualification, not inside a process that has unrelated child workloads.

## Saved result

The relocated macOS run passed in 2.79 seconds.
Maximum individual child memory was about 68.2 MiB.
See `sample-output-final/RESULT.json` for raw command receipts.
The build uses system BLAS, so a new platform need not match the historical payload hash.
The serial and parallel payloads within that run must match exactly.
No production speedup or physical prediction follows from this small test.

## Source and license

`SOURCE_MANIFEST.json` identifies every bundled Fortran source.
`retained_origin` fields are provenance only.
The runner never opens those paths.

The kernel derives from SCTK by Mitsuaki Kawamura and its GPL-licensed source.
The extracted Kweight function preserves the original function body.
The local operator and cache adapters are identified in the manifest.
Their source is supplied here.
See `COPYING` and `ATTRIBUTION.md`.
