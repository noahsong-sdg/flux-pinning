# Exact reuse qualification

This experiment changes the implementation of one scalar gap map.
It does not change the superconductivity model.
Use the sibling pinned IsoME package and its installed Julia dependencies.

Read [the plan](PLAN.md), [results](RESULTS.md), and [independent review](RESULT_REVIEW.md).
The original reference sources remain unchanged.

From this directory, run one bounded test in a new output directory:

```sh
python3 run_qualification.py --julia /path/to/julia --depot /path/to/depot --output result-002
```

Use Julia 1.10.10. The runner forces one Julia and one BLAS thread.
It rejects changed sources and an existing output directory.
It performs no package downloads.

The new adapter uses the project GPL terms in `../portable-kernel/COPYING`.
The pinned upstream source retains its MIT license and attribution.
