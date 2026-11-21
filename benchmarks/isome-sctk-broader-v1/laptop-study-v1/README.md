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
The exact scalar reuse candidate passed 192 full-vector bitwise comparisons.
A matched pair reduced complete runner time from 272.15 to 104.36 seconds on this Mac.
Peak sampled memory increased from 1.15 to 1.56 GiB.
See [the matched results](matched-reuse-v1/RESULTS.md) and [engineering notes](matched-reuse-v1/ENGINEERING_NOTES.md).
This is one paired observation, with unchanged physical and convergence criteria.
A new persistent-worker pair reduced cached arm time from 105.91 to 47.98 seconds.
Both paths retained independent physical starts and matching numerical outputs.
See [the persistent-worker result](persistent-v1/RESULTS.md).
Clean-machine installation and independent-host performance remain untested.
No new resolved SCTK or Al material solve ran in this phase.
The six-material native expansion is paused while this smaller direction is assessed.
All existing registrations, results, failed attempts, and checkpoints remain preserved.

The reports use Simplified Technical English principles.
Full ASD-STE100 vocabulary compliance has not been certified.
No document was published or sent externally.
