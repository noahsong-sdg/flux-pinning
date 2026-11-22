# Next upstream-suite gate

This is a read-only requirements audit. No suite test was started.
The pinned release supplies the three required data files publicly.
Their listed total size is 7496346 bytes. Metadata is in UPSTREAM_SUITE_AUDIT.json.
Availability and size do not establish input normalization, runtime or redistribution rights.

The released test file has active imaginary-axis cases for constant DOS and scalar
Coulomb, variable DOS with fixed and updated chemical potential, and variable DOS
with matrix Coulomb. It also has real-axis cases. Several other cases are commented out.
Do not describe commented code as executed test coverage.

First establish the released suite's behavior on the unmodified pinned source.
Only then compare the patched default under the same inputs and runtime.
Keep any released-baseline failure separate from a patch regression.
Use the two generated test files for opt-in hot/cold route checks.
The integrated Nb pair remains a separate known-result test with explicit scalar inputs.

Prepare a bounded capacity plan before starting the released physical suite.
Include source/data hashes, output reservations, per-case deadlines, cancellation,
measured memory and the same advisory memory policy. No author data request is needed
for the files listed, but actual payload retrieval and validation remain to be done.
A successful local suite does not substitute for a second-host qualification.
No publication, issue or PR is authorized by this audit.
