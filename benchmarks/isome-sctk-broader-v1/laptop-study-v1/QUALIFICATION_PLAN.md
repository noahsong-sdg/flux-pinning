# Portable kernel qualification plan

Registered on 21 November 2026, before the portable numerical run.

## Scope

Test the saved SCDFT pair, cache, tile, and linear-action code outside its original directory.
Use synthetic coefficients. Do not load a material point.
Do not change any registered material acceptance criterion.
Do not start Al or a new Nb material solve.

## Acceptance

1. Check all bundled source hashes before compilation.
2. Compile the saved serial and parallel implementations.
3. Run serial with one worker.
4. Run parallel with one, two, and four workers.
5. Require four completed fixture contexts in each run.
6. Require identical payload bytes across all four runs.
7. Require 1,212,928 payload bytes in each run.
8. Retain build logs, payloads, timings, and source identities.
9. Check the source hashes again after the run.

The fixture tests blocks of one, eight, and sixteen vectors.
It tests unequal side lengths, a short final tile, cache collisions, and changed calculation contexts.
It uses literal saved pair expressions and downstream BLAS calls.
Its synthetic slab is not the production interaction reader.

## Limits and measurements

Use one complete run, with a 180-second total wall limit and a 64 MiB output limit.
Stop only owned child process groups if a hard limit fails.
Report maximum individual child resident memory, including compilation.
Use 512 MiB as a reported target, not a memory termination rule.
Do not infer process-tree peak memory from an individual-child measurement.
Use the operating system's BLAS: Accelerate on macOS, or system BLAS on Linux.
Record the compiler version and operating system.
A new BLAS can change the historical payload hash.
Require equality within the new run, rather than equality across unqualified BLAS versions.

Move the source package into a fresh temporary directory before execution.
Use no retained VM, material input directory, or private static BLAS archive.
Keep the moved sources and output as evidence.
Unit tests must reject changed sources, mismatched payloads, failed commands, and reused output directories.
The timeout test must confirm owned-process cleanup.

## Interpretation

A pass establishes this small fixture's equivalence on the tested host.
It does not establish a material transition temperature, production speedup, or Linux portability.
A later release needs an independent host test and a full material driver.

## Reviewed runner correction

The first relocated numerical run passed and remains preserved.
Independent review then found incomplete deadline admission and an owned-process cleanup race.
The corrected runner checks the deadline before launch, after exit, and around final verification.
It keeps the group leader unreaped until group cleanup, to prevent PID reuse.
Add regression tests for expired admission, post-exit checks, and the output threshold.
Repeat the same numerical qualification once in a new directory.
Preserve the original result and limits.

The disk control polls a stop threshold with 64 KiB reserved for the receipt.
It is not a filesystem quota and can overshoot between polls.
The small fixture's actual retained output must remain below 64 MiB.

The cleanup wait has a separate two-second bound.
On Darwin, signaling a zombie-only group can return a permission error.
Suppress that error only after a valid process census shows no live group member.
A failed or malformed census remains a failure.
The final repeat checks this reviewed cleanup correction under the same numerical criteria.

## Final enforcement scope

The runner checks a 180-second build/run budget by polling and boundary checks.
Source preflight occurs before its measured interval.
Final hashing has checks before and after, rather than an interruptible deadline.
Receipt writing and bounded cleanup can extend beyond that interval.
This is not an operating-system-enforced whole-process deadline.
The final observed build/run sequence took 2.79 seconds and fit the registered scope.
The separate parent invocation also had a 190-second timeout.
