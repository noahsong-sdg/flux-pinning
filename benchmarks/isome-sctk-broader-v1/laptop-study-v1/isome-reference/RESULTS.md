# Real-input Nb reference result

Date: 21 November 2026. Private local result.

## Accepted result

The independent reader accepted all nine temperature solves.
The operational transition bracket is 15.53125–15.625 K.
Its width is 0.09375 K.
The result matches the registered reference bracket.
Each temperature starts from the specified initial state.

| Temperature (K) | Classification | Iterations |
|---:|:---|---:|
| 4 | Cold | 49 |
| 16 | Hot | 746 |
| 10 | Cold | 66 |
| 13 | Cold | 124 |
| 14.5 | Cold | 268 |
| 15.25 | Cold | 809 |
| 15.625 | Hot | 3035 |
| 15.4375 | Cold | 1972 |
| 15.53125 | Cold | 44156 |

Cold means the solver retains a gap above the registered threshold.
Hot means the gap reaches the registered threshold condition.
These labels describe this numerical protocol.
They do not describe an experimental measurement.

## Resource cost

The batch used 293.727 seconds of elapsed time.
The measured child CPU time was 302.645 seconds.
Peak individual-child RSS was 1,249,296,384 bytes, or 1.163 GiB.
Peak sampled descendant RSS was 1,246,085,120 bytes.
The monitor recorded 1,090 samples and no sample errors.
These two memory measurements have different scopes.
The sampled measurement can miss short peaks.

The saved output occupies 5,808,390 bytes, including its receipt.
The 15.53125 K point took 197.780 seconds.
It used about 67% of the batch time.
It is the main target for further cost analysis.

The run used one Julia thread and one BLAS thread.
Dependency installation was outside the measured batch.
The installed shared depot occupies about 907 MB.
The run used a relocated copy on the same Mac.
This does not establish installation on a clean machine.

## Verification

The executed source commit was `fc848045cb53d828428f716a9fb3e029500930bd`.
The runner preserved the pinned model and numerical criteria.
The independent reader rebuilt the bracket from the raw outputs.
The independent review checked source hashes, runtime records, and all nine points.

- [Launch record](LAUNCH_001.json)
- [Independent reader result](INDEPENDENT_READER_001.json)
- [Independent review](RESULT_REVIEW_001.md)
- [Raw results](sample-run-001/RESULT.json)
- [Input conversion](../nb-spectrum-provenance/README.md)

From this directory, check the retained data with:

```sh
python3 read_results.py sample-run-001
```

## Limits and next gate

This is a constant-DOS scalar IsoME calculation with an assumed bare Coulomb parameter.
It is not the resolved SCTK calculation.
It does not explain the difference between their predictions.
The bracket is not an experimental uncertainty interval.
It is not a full-space eigenpair certificate.
No speed improvement has been demonstrated.

Next, test exact reuse of fixed kernel terms against the original function.
Keep the Coulomb ramp and numerical criteria unchanged.
Then compare the complete bracket runs, including compilation and initialization.
A separate-machine installation and input redistribution review remain required before release.
