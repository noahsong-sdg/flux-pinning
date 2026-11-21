# Installation and current-source audit

This directory tests installation of the pinned scalar Nb reference.
It also records a separate audit of current upstream source.
It does not change the frozen physical model or the six-material study.
Read [the measured result and limits](RESULTS.md).

## Reproduce the installation check

Use Python 3.11 or later and an existing Julia 1.10.10 executable.
Keep this directory beside the other study directories.
Allow network access for Julia dependency downloads.

```sh
python3 -m unittest -v test_install.py
python3 run_install.py --julia /path/to/julia --output install-new
```

The output directory must not exist.
The controller copies the pinned environment and vendor source.
It creates an empty depot and removes the host depot from Julia's search path.
It disables startup files and compiled module caches.
It installs dependencies, loads IsoME, and checks the loaded source path.
It saves commands, source hashes, logs, timing, and advisory memory observations.

The bound is 15 minutes, 2 GiB of logical files, and 2 GiB of free disk reserve.
The controller checks the bounds during execution.
It stops only its own process group after failure or cancellation.
It preserves partial downloads and failed receipts.

This checks dependency installation on the same host with an existing runtime.
It does not check a new runtime installation or another operating system.
It does not exercise optional plots or every lazy binary artifact.
Do not compare this installation time with the timed solver results.

## Source audit

Read [the independent upstream review](UPSTREAM_REVIEW.md).
The selected snapshot declares version 2.0.0.
Its commit is `9a203166ac1f65973545c58b10f42a86d5cd46ad`.
The snapshot files are byte-identical to their immutable Git blobs.
See [the source origins](UPSTREAM_ORIGINS.json) and [the blob identities](UPSTREAM_BLOBS.json).
The upstream MIT license is retained in `upstream/LICENSE`.
The source excerpts are evidence; they are not a complete runnable v2 package.

The repeated scalar coupling work remains in this snapshot.
The existing v1 adapter cannot run it without changes.
The measured v1 speedup does not establish a speedup over v2.
Read [the bounded plan](PLAN.md) and [the installation preflight review](INSTALL_PREFLIGHT_REVIEW.md).
