# Independent saved-pair review — 22 November 2026

Verdict: **PASS for released-suite compatibility with the patch default off.**
Both native suites and their separate numerical-health checks pass. The
registered two-arm comparison is complete. No broader physics or performance
claim follows from this result.

## Checks run

I ran `python3 -E -B -S read_results.py compare`. It passed. I also used a
separate Python check to read both consoles, compare the full lists of printed
numeric iteration rows directly, recheck all 60 source pins and inspect the
host and Julia runtime records. Both 3,470-row lists are equal, not only their
hashes. Their joined-row SHA-256 is:
`06aa9e6d36735dbf084369856a36a7e6be931fe581c16cc28268cd119ba273c3`.

Both records join the expected module, driver and released test hashes to the
correct process PID and command. Both use Julia 1.10.10, the declared copied
depot, one Julia thread and one BLAS thread. Baseline has no cache field;
patched has the field and its default is false. Both completion files record
six passes and zero failures, errors or broken tests.

All six brackets match the released assertions in each arm:
[9,10], [7,8], [7,8], [7,8], [9,10], [7,8] K. Both consoles print the same
six corresponding midpoints with half-width 0.5 K.

Neither console contains a registered maximum-iteration, NaN self-energy,
failed-search or ERROR marker. This is the frozen console-health criterion,
not a proof that every possible internal numerical defect is absent.

Both supervisors accepted exit 0 and verified cleanup. Both direct process
PIDs were absent when I checked. All source pins still pass. No frozen code,
input or acceptance criterion was changed for this review. No new Julia run
was made by the reviewer.

## Resource evidence

| Arm | Elapsed seconds | Peak sampled descendant RSS | Monitor errors |
|---|---:|---:|---:|
| Released baseline | 395.085 | 3,810,590,720 bytes (3.55 GiB) | 0 |
| Patched, default off | 391.083 | 3,596,763,136 bytes (3.35 GiB) | 0 |

Both are below their 1,800-second caps; combined elapsed time is about
786.168 seconds, below 3,600 seconds. Memory is advisory. RSS is sampled and
is not a precise isolated Julia allocation peak. Each host record reports
aggregate study bytes below 64 MiB. The final resource checks remain the
parent's responsibility as it adds reports.

Console SHA-256 values:

- Baseline: `e117a8885eeba117f32b04e6d2269a0507fb8f716d89d54d8ab8c4b6bac3287f`
- Patched: `d0d9f81f9290ff705faa9cc4576254585cd953df8da33b74edceeded0ff5dac6`

Full console hashes differ as expected because banners, paths and run times
are not the registered numeric-row equality target.

## What can be claimed

The reviewed patch, with its default cache option off, preserves all six
active released Nb test assertions and the exact printed numeric iteration
trajectories on this Mac with the declared runtime and inputs. The registered
suite and console-health gates pass together.

This does not measure the opt-in cache's speedup. A single sequential pair
with the cache off cannot support a timing or memory improvement claim. It
does not establish full nonlinear-vector equality, experimental accuracy,
second-host portability, coverage of commented released tests or completion
of the six-material benchmark. No regression was found within this registered
scope. Wider scientific validation remains separate.
