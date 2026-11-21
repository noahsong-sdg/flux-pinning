# Persistent worker design

21 November 2026. Private technical note.

## Problem and cause

The previous cached runner starts Julia for every temperature.
Each process loads the same libraries and prepares the same method definitions.
Short solves can spend much of their elapsed time in that repeated setup.
The previous measurements identify this as a candidate cost, not a measured setup-time breakdown.

In simple terms, the program starts the same calculation tool nine times.
The candidate starts that tool once and sends it nine separate jobs.

## Change

The Python controller owns one Julia process group.
It sends one recorded request at a time.
The Julia server calls the unchanged fresh-input worker for each request.
That worker constructs new arguments, console state, and material data.
The nonlinear solver initializes its gap and mixing state inside the call.
The phonon cache also belongs to that call.

The persistent process keeps compiled code available between jobs.
It does not pass a preceding gap into the next solve.
It collects unreachable objects after each job and includes that cost in timing.

This is a small change at the existing process boundary.
It retains the existing calculation and file formats.
A daemon service or network protocol would add deployment and ownership work.
They are not required for this local batch.
A numerical warm start would change the iteration path and needs a separate study.

## Process ownership and failure handling

The controller directly starts the Julia process in its own process group.
It retains the unreaped leader until the reviewed cleanup function handles that group.
There is no child Python controller between the owner and Julia.

Each request has a sequence number, temperature, destination, and fixed spectrum path.
The server publishes a completion file after closing the result files and collecting unreachable objects.
The completion file includes the request hash and worker PID.
The controller accepts it only when all fields match the current request.
An absent marker, early exit, timeout, or mismatched identity fails the arm.

The first point's deadline includes process startup.
Later points have separate deadlines measured by the same sleep-inclusive clock.
The controller polls the shared output root for both arms.
These are checked limits with cleanup tails, not operating-system quotas.
Memory monitoring remains advisory.

## Reset evidence

The kernel-free fixture uses the actual server and fresh-input worker.
Its callback records the input state, then changes the Coulomb argument and iteration allowance.
It changes the mutable spectrum array and adds a poison value to the console dictionary.
The next callback must receive fresh values.

The phonon-frequency range is immutable in the released parser.
The fixture changes the mutable spectrum array instead.
This tests mutable state without changing the numerical implementation.

Three requests use temperatures 10, 16, and 10 K in one process.
The saved reader requires one PID and identical repeated 10 K snapshots.
It checks the fixed parameter reference and rejects leaked poison values.
The fixture performs no gap-map evaluation or nonlinear solve.

The subsequent material pair provides a different check.
Its reader compares the complete temperature search against a fresh isolated-process arm.
Both scalar bits and printed iteration rows must match.
The printed rows remain rounded summaries, not saved full-vector trajectories.
