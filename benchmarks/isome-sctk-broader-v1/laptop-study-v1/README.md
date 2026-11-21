# Laptop superconductivity study

Status: 21 November 2026. Private working draft.

## Guiding question

When can a researcher use an inexpensive isotropic calculation?
When does omitted interaction information change a material-selection decision?

## Files

- [Laptop computation report](LAPTOP_COMPUTE_REPORT.md): the useful performance target and software plan.
- [Nb interaction report](NB_INTERACTION_REPORT.md): physical terms, literature, and the unfinished attribution test.
- [Numerical reliability report](NUMERICAL_RELIABILITY_REPORT.md): failure classes and limits of numerical evidence.
- [Physical IsoME Nb reference](isome-reference/README.md): pinned public inputs, bounded runner, and independent reader.
- [Portable qualification package](portable-kernel/README.md): runnable source, tests, and sample output.
- [Independent readiness audit](INDEPENDENT_READINESS.md): current Nb state, missing inputs, and remaining budget.
- [Qualification plan](QUALIFICATION_PLAN.md): the fixed scope and limits for the new portable run.

## Status

The portable synthetic kernel check passed after relocation on this Mac.
The focused Nb interaction study remains incomplete.
The real-input scalar Nb reference passed its independent reader.
It reproduced the operational bracket 15.53125–15.625 K in 293.7 seconds.
Peak individual-child RSS was 1.16 GiB.
See [the measured results](isome-reference/RESULTS.md).
A bounded kernel profile is complete. No speed improvement has been demonstrated.
See [the profile results](kernel-profile-v1/RESULTS.md).
No new resolved SCTK or Al material solve ran in this phase.
The six-material native expansion is paused while this smaller direction is assessed.
All existing registrations, results, failed attempts, and checkpoints remain preserved.

The reports use Simplified Technical English principles.
Full ASD-STE100 vocabulary compliance has not been certified.
No document was published or sent externally.
