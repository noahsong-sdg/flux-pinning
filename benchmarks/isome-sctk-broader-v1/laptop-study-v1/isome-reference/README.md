# Physical Nb reference with IsoME

This package reproduces one specified scalar Nb model.
It uses real public interaction input, rather than synthetic coefficients.
It does not perform upstream DFT or DFPT.
It is not the resolved SCTK model.

## Model

Use the bundled projected Nb spectrum, constant DOS, and assumed bare mu = 0.30.
The electronic scale is 10,000 meV and the consistently converted cutoff is 9,000 meV.
The target is the original operational nonlinear gap-threshold bracket.
The expected bracket is 15.53125–15.625 K.
It is not an experimental uncertainty interval or a full eigenpair certificate.
See [the execution contract](PLAN.md).

## Installation

Keep this directory beside `portable-kernel` in the parent study directory.
Use Julia 1.10.10 and Python 3.11 or later.
The source includes IsoME 1.0.4 at the pinned commit.
The manifest pins its dependencies and uses a relative vendor path.

Install the pinned Julia dependencies before the timed run:

```sh
JULIA_PKG_PRECOMPILE_AUTO=0 julia --startup-file=no --project=env -e 'using Pkg; Pkg.instantiate(;allow_autoprecomp=false)'
```

This command can download packages and binary artifacts.
Installation time and storage are separate from solver costs.
The first host qualification reuses an installed depot of about 907 MB allocated.
That depot is not bundled with the source package.
A separate-machine installation test remains necessary.

## Tests and execution

Run the offline tests:

```sh
python3 -m unittest -v test_reference.py
```

Run one bounded reference batch:

```sh
python3 run_reference.py --output result-001
```

Select an existing runtime and depot if needed:

```sh
python3 run_reference.py --julia /path/to/julia --depot /path/to/depot --output result-002
```

The runner rejects an existing output directory.
It performs no dependency installation during the timed run.
It starts each temperature independently.
It stops on a solver failure or changed classification.
It preserves partial output and records the failure.

The checked batch budget is 40 minutes.
The point budget is seven minutes, with a full point reservation required before launch.
The deadline clock includes system sleep.
The output control is a polled threshold below 64 MiB, not a filesystem quota.
Memory observations remain advisory.
Unavailable samples are recorded as unavailable, rather than zero usage.
Sampled descendant RSS includes monitoring children and is not a continuous group peak.

Check the saved outputs independently:

```sh
python3 read_results.py result-001
```

The independent reader does not import the runner or upstream solver.
It checks sources, physical parameters, native argument mutations, termination, and bisection order.
It reconstructs the bracket rather than trusting the final summary.

## Evidence and limits

The bundled historical fixtures test the readers without running physics.
Their runtime metadata is synthetic and clearly labelled.
New runs must record their actual loaded source and runtime.
A same-machine relocation with a shared depot does not prove clean-machine portability.
A full resolved SCTK calculation and the Nb interaction ablations remain separate work.

## License

The vendored IsoME source retains its MIT license and author attribution.
The project adapters use the GPL terms supplied in `../portable-kernel/COPYING`.
See `INPUTS.json` for exact source identities and retained origins.
No upstream endorsement is implied.
