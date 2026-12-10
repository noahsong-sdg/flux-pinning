# Independent baseline review — 22 November 2026

Verdict: **PASS for the registered baseline gate.** The patched-default arm
can proceed after its fresh resource and source checks. No retry or change to
physical inputs or acceptance criteria is needed.

## Evidence checked

I read PLAN.md, PLAN_REVIEW.md, the direct Julia driver, the released test file,
the result reader, runtime admission and the saved baseline output. I did not
run Julia, install dependencies, alter frozen source or change solver settings.

I independently ran:

- `python3 -E -B -S -m unittest discover -v`: all eight reader tests passed
  in 0.036 seconds.
- A SHA-256 check of all 60 entries in SOURCES.json: all passed before and
  after the baseline. Both vendor test files equal the released test file.
- `python3 -E -B -S read_results.py baseline`: passed.
- Separate JSON, TOML and console checks: the PID, command, module, test and
  driver joins passed. The recorded process PID was absent in a final ps check.

The runtime admission binds the expected Julia executable SHA-256 and the
copied depot's complete 20,601-file inventory. That inventory equals the
original accepted copy. The saved runtime uses Julia 1.10.10, that depot,
one Julia thread and one BLAS thread. The baseline has no cache option.

## Saved result

All six native assertions passed. Their brackets, in released order, are:
[9,10], [7,8], [7,8], [7,8], [9,10], [7,8] K. The console prints six matching
midpoints with a half-width of 0.5 K. COMPLETE.toml records six passes and
zero failures, errors or broken tests.

The supervisor records exit 0, accepted completion and verified cleanup.
Elapsed time was 395.085 seconds, below the 1,800-second bound. The recorded
aggregate study size was 17,760,604 bytes, below 64 MiB. It sampled 1,468
memory observations, with a peak descendant RSS of 3,810,590,720 bytes
(about 3.55 GiB), and no monitor errors. Memory remains advisory.

No registered numerical-failure marker is present: no maximum-iteration
termination, NaN self-energy termination, failed Tc search or ERROR marker.
This passes the registered console-health check; it does not prove that no
unobserved numerical defect exists.

There are 3,470 printed numeric iteration rows. Their registered joined-row
SHA-256 is:
`06aa9e6d36735dbf084369856a36a7e6be931fe581c16cc28268cd119ba273c3`.
The complete console SHA-256 is:
`e117a8885eeba117f32b04e6d2269a0507fb8f716d89d54d8ab8c4b6bac3287f`.

## Claim boundary

This baseline reproduces the six active released Nb test assertions on this
Mac and runtime. It does not establish experimental accuracy, full nonlinear
vector equality, second-host portability or completion of the six-material
programme. The commented released cases remain untested.

The next arm must use the frozen patched source with the cache default off.
A paired pass would show released-suite compatibility at that default. It
would not measure the opt-in cache's speedup. The full row streams must match,
and the patched arm must also pass the separate numerical-health gate.
