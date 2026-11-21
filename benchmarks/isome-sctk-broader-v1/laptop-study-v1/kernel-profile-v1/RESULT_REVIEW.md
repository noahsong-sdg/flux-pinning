# Independent fixed-kernel profile review

21 November 2026. **PASS for the declared fixed-input kernel measurement.**
No kernel or material solver was rerun during this review.

The saved plan and script match the pre-run identities:

- `PLAN.md`: `6138eaabfc5813419a12ada58c4e70a9f9fed6bb4c4afbde2beb84bed66c054c`.
- `profile.jl`: `0cef62412329a9653da5bcd7205254e40c0cec7b46340599cafde9317df3ae38`.

All 46 relocated input-manifest entries and the qualified supervisor hash passed independent checks.
The command binds that relocated Julia project and the reviewed script.
Source tracing confirms one warm call, one allocation call, 50 timed calls, and 200 profiled calls.
It calls the unchanged scalar `eliashberg_eqn`, not the nonlinear solver.

The saved measurements match Julia 1.10.10 and one Julia and BLAS thread.
They record 1,071 uniform frequencies, no sparse sampling, and temperature 15.53125 K.
Cutoff is 9,000 meV, effective mu_ME is 0.2908080928150608, and Coulomb weight is 1.
The flat initial gap is 2.3043041698061617 meV.
Saved first-component outputs are finite: Z 2.2493457449762806 and gap 0.21778599723414838 meV.
These are one-map responses, not converged gap values or new transition classifications.
Only these output components were retained; this profile is not a full-vector equivalence certificate.

| Measurement | Result |
|---|---:|
| Allocation in one warmed call | 66,284,320 B; 63.21 MiB |
| Wall time for 50 warmed calls | 0.19217875 s |
| Mean of those calls | 3.843575 ms |
| Supervised command wall time | 7.710874958 s |
| Recorded whole interval | 7.711046209 s |
| Maximum individual-child RSS | 1,053,835,264 B; 1,005.02 MiB |
| Final output size | 8,662 B |

The command stayed within 180 seconds and the 64 MiB polled output threshold.
The receipt records the qualified zombie-only cleanup outcome, with no live owned-group members observed.
Memory remained advisory. No sampled descendant-RSS series is saved for this profile.
Allocated bytes are cumulative allocation traffic, not simultaneously resident memory.
The RSS observation includes Julia startup and profiling; it is not the kernel's isolated live-memory requirement.

The profile is nonempty and reports 456 snapshots. Neither log nor report contains a buffer-full warning.
The script configured a one-million-entry buffer, but did not save raw buffer occupancy or a separate fullness flag.
Thus no truncation was observed; raw-buffer completeness is not independently certified from a saved buffer dump.

Samples reach native lines 283–286 and 290, including indexing, broadcast materialization, and array allocation.
Flat profile counts overlap across stack frames and must not be added as independent time fractions.
The result supports evaluating reuse of fixed phonon combinations as a candidate improvement.
It does not measure an end-to-end solver speedup or establish costs for later gap shapes and Coulomb-ramp values.
An optimized implementation would need a separate response-equivalence and resource review.

Evidence SHA256:

- `result-001/RESULT.json`: `339a37555b637087bc754c98b96e979c0f48d5f64c5c3b150ab474b61319602a`.
- `result-001/MEASUREMENTS.toml`: `30811290ecd7339bc4a522cf74639258497be527885a36fb88b6e3653c32b09b`.
- `result-001/PROFILE.txt`: `534ca778c56fe3cb4f68d816d4f106d77b77d28ee057afdfbf0e806217538a04`.
