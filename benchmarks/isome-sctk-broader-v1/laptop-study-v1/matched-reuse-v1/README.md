# Matched real-input Nb calculation

This experiment compares original and cached implementations of the same scalar model.
It does not compare two physical interaction models.
Read [the frozen plan](PLAN.md) and [engineering notes](ENGINEERING_NOTES.md).

Use Python 3.11 or later and Julia 1.10.10.
Install the sibling reference package's pinned dependencies before timing.
No package downloads occur during these runs.

From this directory, run offline tests:

```sh
python3 -m unittest discover -p 'test_*.py' -v
```

Run the larger-grid kernel qualification in a new directory:

```sh
python3 run.py --phase qualify --julia /path/to/julia --depot /path/to/depot --output qualification-003
```

After reviewing that qualification, run one bounded material pair:

```sh
python3 run.py --phase benchmark --julia /path/to/julia --depot /path/to/depot --output result-002
```

The runner rejects an existing output directory or changed pinned sources.
The batch uses one Julia thread and one BLAS thread.
Both arms use independent starts at every temperature.
Memory measurements remain advisory.
The combined batch is bounded below 40 minutes of checked time.
Cleanup, receipt writing, and boundary checks have the limits described in the plan.

Check saved data without running Julia:

```sh
python3 compare.py result-001
```

Check archive hashes and repeat the reader after isolated temporary restoration:

```sh
python3 check_saved_package.py result-001
```

This command invokes no Julia or VM. It does not test a fresh solver installation.

Generated package copies remain on the original host.
Their checked archives are retained in Git instead of duplicate vendor trees.
After a fresh checkout, restore a saved package copy before the reader check:

```sh
cd result-001
tar -xzf study.tar.gz
cd ..
python3 compare.py result-001
```

Verify archive and file hashes against `ARCHIVE.json` when transferring evidence.
The original host copies and failed qualification remain preserved.
The generated solver retains upstream whitespace so that its exact source edits remain auditable.

The new adapters use the project GPL terms in `../portable-kernel/COPYING`.
The pinned IsoME source retains its MIT license and attribution.
A public release still requires input redistribution review and a clean-machine installation test.
