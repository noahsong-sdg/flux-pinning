# Persistent Julia worker experiment

This experiment reuses compiled code, not a preceding superconducting state.
It uses the qualified cached scalar Nb model.
Read [the frozen plan](PLAN.md) before execution.

Use Julia 1.10.10 and the sibling reference package's installed dependencies.
Use Python 3.11 or later for the controller.
Do not install packages during a timed run.

From this directory, run offline control tests:

```sh
python3 -m unittest discover -p 'test_*.py' -v
```

Run the kernel-free reset fixture in a new directory:

```sh
python3 run.py --phase qualify --julia /path/to/julia --depot /path/to/depot --output qualification-001
python3 read_results.py --fixture qualification-001
```

After independent review, run a new matched pair:

```sh
python3 run.py --phase benchmark --julia /path/to/julia --depot /path/to/depot --output result-001
python3 read_results.py result-001
```

The original files and prior experiments remain unchanged.
The runner rejects changed pinned sources and an existing output root.
The isolated arm uses the previous cached implementation without numerical changes.
The persistent arm calls the same fresh-input worker for each temperature.
It collects unreachable objects after each point and includes that time in its result.

Each persistent request is recorded before dispatch.
A completion marker binds the request, temperature, destination, and worker PID.
No completion marker means no accepted point.
A failed worker, timeout, or cancellation leaves a failed receipt and partial output.

Memory observations stay advisory.
The point, arm, output, and batch limits remain as specified in the plan.
This is one fixed-order pair, not a general laptop performance claim.
A separate-machine installation remains untested.

The adapter uses the GPL terms in `../portable-kernel/COPYING`.
The unchanged IsoME source retains its MIT license and author attribution.
