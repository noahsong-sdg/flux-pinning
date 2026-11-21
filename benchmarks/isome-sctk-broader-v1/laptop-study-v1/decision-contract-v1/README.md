# A checked superconductivity decision

## Purpose

Return one checked record from the qualified Nb scalar calculation.
Use Python 3.11 or later. The interface needs only the standard library.
The solver needs the pinned Julia environment in `../current-scalar-v1`.

This is the first supported profile. It is not a general material-input converter.
It uses released interaction data. It does not run DFT or DFPT.
The CLI rejects other profiles before it starts a solver.

## Commands

Run these commands from this directory:

```sh
python3 tc.py validate
python3 -m unittest discover -v
python3 challenge.py
python3 tc.py assess --output ../current-scalar-v1/result-001 --threshold 12 --threshold 15.5 --threshold 16
```

To run a new original/cached pair, supply the Julia executable and installed depot:

```sh
python3 tc.py run --julia /path/to/julia --depot /path/to/depot --output fresh-pair --threshold 12 --threshold 15.5 --threshold 16 > fresh-decision.json
```

The output directory must not exist. The command does not install packages.
It uses the original runner's time, disk, and memory policies.
It retains failed and partial evidence. It does not retry a failed run.
Solver receipts go to standard error. The decision record goes to standard output.
A refused decision returns status `refused` and exit code 2.

## Meaning of a decision

`above` means that the bracket's lower bound exceeds the selected temperature.
`below` means that the upper bound is below that temperature.
All other cases return `unresolved`, including equality at an endpoint.

These statements apply to the specified interaction model and stopping protocol.
They do not establish an experimental transition or an error bar for a real sample.
The native iteration check is not an independent full-equation residual certificate.
Input hashes verify byte identity. They do not prove that source physics is correct.
Metadata declarations are checked against the qualified profile; units cannot be
deduced from an arbitrary numeric array.

## Why this change

The existing runner already checks source identity, termination, and paired outputs.
The missing step was a compact interface that includes assumptions and a decision.
Without that step, a user can copy a bracket without its limits.
The new CLI calls the existing reader. It does not create another stopping rule.
This is smaller and easier to check than a new solver or a general workflow system.

## Validation limits

The challenge contains known development cases. It is not a blinded test.
It does not compare agents, expert users, or other workflow software.
The interface deliberately rejects unqualified inputs instead of guessing their meaning.
We must test held-out valid inputs before extending its scope.
The fresh pair repeats a local numerical comparison. It does not establish general speedup.
The fixed execution order and other open applications can affect elapsed time.
Second-host tests and an input redistribution review remain open.

Read `PLAN.md` for criteria and limits. Read `CHALLENGE.json` for fixture outcomes.
