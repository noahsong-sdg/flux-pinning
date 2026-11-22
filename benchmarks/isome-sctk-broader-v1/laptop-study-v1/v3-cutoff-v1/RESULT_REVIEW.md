# Independent V3Si high-cutoff result review

**PASS for the prospectively registered high-cutoff numerical gates.** No Julia calculation was rerun. This result does not certify experimental Tc or the low-frequency input model.

Replayed the unchanged saved reader and reproduced AUDIT.json exactly. Verified all 63 current source/input pins and their PROCESS map, rc0/accepted status, exact command and runtime source/PID/thread joins, owned cleanup, and absent PID 95540. Checked 24 resolved roots and 312 saved point joins, physical context, converted μ, bisection trajectories, monotonic sampled eigenvalues, frequency counts, and reported eigenpair gates. Frequency counts range from 19 to 354. Maximum reported eigenpair residual is 2.959535908311474e-15. Eigenvectors are not saved, so that residual was checked against the gate rather than recomputed.

All four μ settings pass both cutoff40→80 interval-gap tests, both grid200→400 interval-gap tests, and the union-width gate. The compared intervals overlap or touch; this means zero interval gap at the registered resolution, not identical crossings.

| μ_AD | High-cutoff union K | 4.2 K / 10 K labels |
|---|---|---|
| .10 | 45.438009–45.499260 | escalate / escalate |
| .08 | 47.488072–47.552785 | escalate / escalate |
| .13 | 42.541899–42.613522 | escalate / escalate |
| .15 | 40.736222–40.801463 | escalate / escalate |

The old 10/20 panel labels remain unresolved and unchanged. The 20-factor grid200 brackets reproduce the prior saved brackets exactly. This follow-up supports higher-cutoff numerical stability within the same scalar model and primary support convention. It does not prove an exact infinite-cutoff limit or remove input-tail uncertainty. The eight new screen labels are coupled follow-up outcomes, not independent held-out trials. Do not silently replace the original 22-agreement/10-unresolved panel count.

The measured controller interval is 31.572816291358322 s, including 31.5395908751525 s execution. Logical output is 163,251 bytes. Sampled descendant RSS peaks at 1,519,206,400 bytes over 118 samples with zero observer errors. Memory remains advisory; it is not an enforced cap. Cleanup reports `permission_denied_but_no_live_group_members`; the recorded PID is absent. The console is empty. All values are below the registered time/output limits. This is one measured run, not a performance claim.

The legacy-left versus primary moment differences remain moment sensitivity only. The native AD frequency filter prevents inferring legacy native AD or Tc from the descriptive legacy moments.

Evidence hashes:

- SOURCES.json: `12cb3c1409029cf6ad3af379586d0133842530711b39557dce72d3661ecaa820`
- result-001/PROCESS.json: `56b58048a50670b368778fc5010f934a61443503907ccdedcc3389c53866323f`
- result-001/AUDIT.json: `bd51c6116d4b200ec0614ce7d7babe4f0c7105e53d30f6acf854aa52bd879313`
- Original panel summary: `3d728b37c2daa61679145e86e18f1c32e306549693cd6fe8a8a33443dbe91080`

Review scope was saved-data/source verification only. No simulation, reference edit, acceptance-rule change, or automatic rerun occurred.
