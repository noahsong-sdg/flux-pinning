# Exact scalar reuse with current IsoME

This experiment compares the original and cached scalar kernels in pinned IsoME 2.0.0.
It uses the same released Nb spectrum as the earlier reference.
Read [the frozen plan](PLAN.md) and [independent preflight](PLAN_REVIEW.md).
Read [the measured result and its limits](RESULTS.md).

The native v2 parser uses 100 spectrum points for this input.
Its native mixing schedule has a 0.6 floor.
These differ from the old v1 reference.
Do not compare the versions as identical numerical implementations.
The registered comparison is original v2 against cached v2.

Use Julia 1.10.10 and Python 3.11 or later.
The environment pins dependencies and a relative vendor path.
The full source module matches commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
The unchanged source retains its MIT license.
The local adapter uses the GPL terms in `../portable-kernel/COPYING`.
The input redistribution check remains separate from source licensing.

Install dependencies before a timed run if no qualified depot is available:

```sh
JULIA_PKG_PRECOMPILE_AUTO=0 julia --startup-file=no --project=env -e 'using Pkg; Pkg.instantiate(;allow_autoprecomp=false)'
```

Do not resolve newer dependency versions during a measurement.
The experiment uses compiled modules disabled in both arms.
Each arm includes loading, fresh parsing, cache construction, solving, output, and collection.
The runner does not install packages.

```sh
python3 -m unittest discover -p 'test_*.py' -v
python3 run.py --phase qualify --julia /path/to/julia --depot /path/to/depot --output qualification-new
python3 read_results.py qualification-new/qualify
```

After the qualification passes independent review:

```sh
python3 run.py --phase benchmark --julia /path/to/julia --depot /path/to/depot --qualification qualification-new/qualify --output result-new
python3 read_results.py --qualification qualification-new/qualify result-new
```

Output directories must not exist.
The controller requires fresh source hashes and enforces time and disk limits.
Memory monitoring stays advisory.
Each nonlinear point waits for controller admission before execution.
A solver warning, exhaustion, NaN-state failure, or changed output fails the run.
Partial and failed outputs are retained.
No public release or upstream issue is sent by these commands.
