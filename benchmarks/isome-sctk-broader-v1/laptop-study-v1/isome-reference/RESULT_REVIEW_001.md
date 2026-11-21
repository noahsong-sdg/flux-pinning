# Independent scalar Nb result review

21 November 2026. **PASS: the specified operational nonlinear bracket was reproduced.**
This review executed no material solver and changed no scientific source or output.

## Saved evidence

The independent command `python3 -B read_results.py sample-run-001` passed.
It reconstructed all nine decisions from native raw, parsed, runtime, and trace files.
It checked the current source manifest, expected parameters, runner identity, and supervisor identity.
The expected bracket was not substituted for any individual decision.

The sequence was 4 C, 16 H, 10 C, 13 C, 14.5 C, 15.25 C, 15.625 H, 15.4375 C, and 15.53125 C.
Here C and H mean the registered cold and hot classifications.
The accepted interval is **15.53125–15.625 K**, with width **0.09375 K**.
It is an operational model interval, not experimental uncertainty or a full eigenpair certificate.

Additional checks joined every point's temperature, command, output directory, raw summary, and actual loaded module path.
Commands used the relocated project and entry point, with startup and history files disabled.
All runtime records identify Julia 1.10.10 and one Julia and BLAS thread.
They report the vendored IsoME module hash and ILP64 OpenBLAS configuration.
The launch records commit `fc848045cb53d828428f716a9fb3e029500930bd`, AC power, and 12,144,963,584 free bytes.
These records establish same-machine relocation with a shared depot, not an independent dependency installation.
The installed dependency depot was not independently rehashed in this review.

All nine receipts record the qualified Darwin zombie-only cleanup outcome.
The implementation returns that outcome only after its bounded census finds no live owned-group member.
A current process check found no Julia or reference runner process.
This does not turn sampled process observations into a continuous lifetime guarantee.

## Measured resources

| Observation | Saved value |
|---|---:|
| Checked batch wall time | 293.726950833 s |
| Child CPU time, including monitoring children | 302.645189 s |
| Maximum individual-child RSS | 1,249,296,384 B; 1,191.42 MiB |
| Peak sampled descendant RSS | 1,246,085,120 B; 1,188.36 MiB |
| Descendant observations | 1,090; no recorded sampling errors |
| Output size, including result receipt | 5,808,390 B |

Each point finished within 420 seconds, and the batch stayed below the 2,400-second checked budget.
The final output stayed below 64 MiB. That threshold remains polled, not a filesystem quota.
Memory observations remain advisory. Individual and sampled descendant RSS are different measurements.
Receipt serialization, source preflight, installation, and review are not all included in the solver wall measurement.
Therefore this is not a total fresh-machine workflow cost.

The final 15.53125 K point used 44,156 iterations and 197.780492709 seconds.
It returned gap 0.03947341352415667 meV and Z 2.3110429530691428.
That point consumed **67.33%** of the measured batch wall time.
The result identifies a slow operating condition, not a measured function-level bottleneck.
Source inspection supports testing exact reuse of fixed phonon-index combinations separately.
It does not justify claiming a cache speedup without profiling and response-equivalence checks.
Any candidate must preserve the changing gap weights, initial Coulomb ramp, and arithmetic convention.

## Spectrum provenance

The sibling converter reproduced the frozen input byte for byte from the retained 100-row release file.
The raw source SHA256 is `073acfb3f21156e043baadcab0e11c250ffb2a20af94579e0976da287746693a`.
The converted input SHA256 is `c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3`.
Conversion multiplies frequency by 13605.662285137 meV/Ry and leaves the spectral amplitude unchanged.
A corrupted temporary source was rejected. The command uses exclusive creation for its destination.
These are numerical provenance checks, not a redistribution-rights determination.
The release asset's public redistribution review remains pending.

## Acceptance limits

This is a real-input scalar IsoME model reproduction, beyond the earlier synthetic kernel test.
It does not reproduce upstream DFT or DFPT, resolved SCTK, or the full Nb interaction-attribution study.
It does not establish experimental Nb Tc or the stronger continuous linear-instability certificate.
Local update convergence and the registered gap threshold remain the operational definition.
No second material run or optimization run is needed to substantiate this narrow closeout.

## Evidence identities

| Evidence | SHA256 |
|---|---|
| `sample-run-001/RESULT.json` | `d8159bb825cfa0bb49e55f53457d1edf8555b441e2226216e7206b2534abde7f` |
| `LAUNCH_001.json` | `0c4c72b05d1346c3bda5b8450ef07c3b0a27d8222e22da42429a6e7282c9424e` |
| `EXECUTION_001.log` | `7a624ef41507ae75ed3fe6d20786ebfdd8a9048436233b26b5bc979260655c57` |
| `INDEPENDENT_READER_001.json` | `fe330e8f5c729c9a65f58d07dad842d9771b25a55d93d9e142be871bb04ca090` |
| `../nb-spectrum-provenance/convert.py` | `dc74d16039da21ea6b2d4a9434ec51fb2ce60148f12d2ab85c27d1e385203ba9` |
