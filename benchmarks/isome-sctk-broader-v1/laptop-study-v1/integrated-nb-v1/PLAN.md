# Integrated opt-in Nb pair

Register before Julia execution. No new physical model, input or acceptance tolerance.
Preserve all previous source trees, results and failure records.

Run the native integrated patch at IsoME base commit
9a203166ac1f65973545c58b10f42a86d5cd46ad. Its production bytes must equal the
independently checked cache-patch-v1/cold-confirmation-v1 candidate.
Do not include the old generated method. Both arms call the same native solve_eliashberg.
Original uses cache_scalar_phonons=false. Cached uses true. Verify every parsed point.

Keep the same Nb input bytes, parser settings, physical parameters, native mixing,
Coulomb conversion, fresh BCS state at each point, endpoints and seven bisections.
Keep the 0.01 meV gap threshold, 1e-5 relative setting, 100000 iteration cap,
minimum15/ramp10/sparse2K controls. Expected known bracket:15.4375–15.53125K.
Require exact equality of all nine scalar-bit, iteration-count and printed-row records
between arms and the pinned historical decision-contract fresh-pair audit.
This is a known-result integration check, not a blinded prediction or experimental validation.
Do not tune, retry, add temperatures or reinterpret a failed solve as a score.

First run one fresh parser and 144-vector kernel qualification, then obtain independent
saved-output approval. Only then run one original-first native pair.
The driver uses literal integrated source snapshots; no solver function is generated.
The reader keeps the original physics, termination, scalar-bit and iteration-row checks.
It additionally binds actual cache selection, module path, source snapshot, source pins,
whole-run completion and outer/arm receipt agreement.
Only the controller's internal pre-completion check can omit the qualification parent receipt.
Public saved-data checks must require it.

Limits: qualification180s, pair2400s, arm1200s, point420s; two numerical phases <=2580s.
Use the existing reviewed external supervisor, with its cleanup reserve within each cap.
Aggregate all phase outputs <=64MiB and retain >=1GiB free disk. Memory stays advisory.
Use existing Julia1.10.10/depot with one Julia/BLAS thread and compiled modules disabled.
No install, second host, full upstream physical suite or paid resource is included.
Whole phase clocks retain the documented helper-import/final-write scope caveat.

Negative tests must reject missing/swappedcacheflag, old module/source bindings,
stale or missing qualification parent completion, failed whole-run receipt and mismatched arms.
Freeze source pins and pass independent preflight before native execution.
The package is private. Input redistribution remains unverified. No issue/PR is authorized.
