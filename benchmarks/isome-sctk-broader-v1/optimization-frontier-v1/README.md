# Apple Silicon SCDFT optimization frontier

This is a read-only feasibility and optimization study. It does not launch a
solver, alter a saved scientific state, or authorize the unfinished benchmark.

Run the deterministic reconstruction:

```sh
python3 analyze.py
python3 -m unittest -v test_analyze.py
```

The analysis uses the independently accepted Nb-D 4 K point as its only
complete native cost anchor. Extrapolations are labeled Nb-equivalent because
runtime scaling for the other materials has not been measured.

The study deliberately separates:

- measured facts;
- workload arithmetic;
- dimension-based scaling proxies;
- optimization hypotheses;
- qualified end-to-end improvements.

See [REPORT.md](REPORT.md) for the decision and remaining experimental gate.

