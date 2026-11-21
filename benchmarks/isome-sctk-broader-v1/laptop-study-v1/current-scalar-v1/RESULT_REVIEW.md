# Independent current-v2 pair review

Decision: **PASS for the registered matched operational bracket.** This is one fixed-order pair on one host. It is not an experimental Nb transition-temperature validation.

I ran the standard-library saved reader. I also checked all 32 source pins against current bytes, the recorded result map, and commit `9ec156e033ac13a649e0e55fa63bc6b94728e877`. The exact generated cached function matches the independent three-edit reconstruction. Both original and cached functions remain separate; the upstream original is unchanged. No Julia or material solve was rerun.

## Numerical evidence

All 18 saved points passed the literal reader. Each arm has nine fresh parser/material states. The full parsed parameter map matches qualification, including spectrum/grid hashes, native mixing, bare mu 0.3, electronic scale 10000 meV, cutoff 9000 meV, minimum gap 0.01 meV, convergence threshold 1e-5, and minimum iterations 15. Each point retains unchanged input arguments after solving. The recorded sequence markers match the temperature and index.

Both arms produce the operational bracket **15.4375–15.53125 K**, width 0.09375 K. Their temperatures, classifications, scalar Float64 bits, iteration counts, and hashes of all printed iteration rows match. The independent result equals saved `AUDIT.json`.

| Temperature (K) | Classification | Iterations in each arm |
| --- | --- | --- |
| 4 | cold | 43 |
| 16 | hot threshold | 621 |
| 10 | cold | 58 |
| 13 | cold | 107 |
| 14.5 | cold | 231 |
| 15.25 | cold | 699 |
| 15.625 | hot threshold | 2497 |
| 15.4375 | cold | 1727 |
| 15.53125 | hot threshold | 80134 |

Every trace has exactly one permitted termination. No warning, NaN-state failure, or iteration-exhaustion message appears. Threshold termination uses the documented NaN gap sentinel with finite Z; it is not treated as a failed nonlinear state. These saved scalar and printed-row checks do not establish full nonlinear-vector identity. The earlier qualification separately established 144 bitwise full-vector kernel cases.

The v2 parser resamples onto 100 spectrum points and uses a native mixing floor of 0.6. The historical v1 comparison used 1000 points and floor 0.5. Its bracket was 15.53125–15.625 K. This experiment does not isolate the cause of that cross-version shift. Neither coarser spectrum sampling nor mixing alone can be assigned the difference from these data.

## Resources and process evidence

The original arm took **433.9604241666384 seconds**. The cached arm took **100.56914249993861 seconds**. Their observed ratio is **4.31504548**, a 76.83% shorter cached interval. The whole controller took 534.6053652917035 seconds, including both arms and its audit. Do not add the audit again. Child CPU totals are 454.689748 and 104.75123 seconds.

`HOST.json` discloses focused Python tests and package build/typecheck activity during the original arm. The order was fixed, with a shared installed depot and one host. Consequently, these timings do not establish a universal or controlled causal speedup factor. They include loading, parser work, cache construction, nonlinear solves, output and collection; dependency installation is outside scope.

Sampled descendant RSS peaked at 2,353,168,384 bytes in the original arm and 2,658,549,760 bytes in the cached arm. There were 1579 and 368 samples respectively, with no observation errors. The raw individual-child high-water values are cumulative process accounting: 2,349,465,600 and 2,655,453,184 bytes. Memory is advisory. This pair shows no memory reduction; RSS is not per-call allocation or retained-cache size.

Each process record matches the outer result, its exact phase/output/qualification command, runtime PID, source identity, and single Julia/BLAS thread settings. Both exited zero and recorded owned cleanup with the Darwin no-live-group-members census. PIDs 73481 and 85669 were absent at independent review.

Both arm intervals are below 1200 seconds; the controller is below 2400 seconds. The saved logical output is 19,419,632 bytes, below 64 MiB. The pinned runner checks the 420-second point deadline before marker reset and requires full point admission. It polls shared output and free-space thresholds. Individual point wall intervals and a continuous disk history are not saved, so those are execution-path checks rather than separately reconstructed continuous proofs. Preflight and receipt/cleanup tails are not a hard whole-process deadline guarantee.

## Evidence hashes

- `SOURCES.json`: `3bcd2154199209192840a57d9f9b4d1d2ce89ebd4bc6efcccd9004cc6aa53330`
- `HOST.json`: `4b313086cdc21afee99a0d0a4cdfe1844e99cfcf5156c433a138929b7872c786`
- `result-001/RESULT.json`: `b6e699728634463ef0964d20f170b8649be216ff96a11ea22691993db01d9dbd`
- `result-001/AUDIT.json`: `01f0f48a4b6f99d370710183fef96c558bfe6002a4d2cd2097c4db98d7374f5c`
- `result-001/original/PROCESS.json`: `6ffdb305bd4e54e7636363072013d5c788e1329f03bc51e11a1456e5a2bcd70b`
- `result-001/cached/PROCESS.json`: `92a01dc7a4264b8a5358d5505ade9dfbe57fd35ae7fbb98d967cfd11803b56f2`
