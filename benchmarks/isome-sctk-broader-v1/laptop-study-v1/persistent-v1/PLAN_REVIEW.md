# Independent preflight review

GO for the kernel-free reset fixture only. No material solve is authorized by this review. No Julia process was started during this review.

The traced path is `run.py` → unchanged package preparation → `session.run_session` → actual `fixture.jl` and `server.jl` → unchanged `converted_worker` → corrupting fixture callback. Each callback receives new arguments, parser console state, and material arrays. The callback records its initial state, then mutates arguments, a material array, and console state. The saved reader requires fresh snapshots for 10, 16, and 10 K, including identical repeated 10 K snapshots. This is a direct reset test, not evidence of an executed nonlinear solve.

The server frames TOML with base64 on stdin. Each request binds its sequence, temperature, fixed spectrum, and unique destination. Completion is published by same-directory rename after the callback and garbage collection. The controller requires exact completion fields, request digest, and worker PID. Startup belongs to the first point's 30-second deadline. It uses the sleep-inclusive clock and reserves a full point before each request. The fixture has a 180-second checked arm budget and a shared polled 64 MiB output threshold. Source preflight and final receipt/cleanup tails do not constitute an operating-system hard deadline.

Python directly owns the Julia process group. WNOWAIT retains the leader until the qualified cleanup path signals or verifies its group and reaps it. SIGINT and SIGTERM pass through cleanup and both failed receipts. The fixture uses no nested Python controller. Existing output roots are refused. Memory sampling is advisory and preserves observation errors.

## Checks run

- `python3 -B -m unittest discover -s . -p 'test_session.py' -v`: all six tests passed in 0.472 seconds.
- Parsed all four Python files with `ast.parse`: passed.
- Called non-dispatch `run.verify()`: all 12 current source pins and inherited source/input closure passed.
- Read the full server, fixture, controller, saved reader, and test paths. Also traced the unchanged converted worker and qualified process cleanup.

The tests cover stale completion identity, expired deadlines before marker acceptance, shared output limits, direct-worker timeout cleanup, early exit, and actual controller SIGTERM with failed receipts and no live worker. No numerical test was run.

## Conditions before material activation

Require the completed real-server fixture result and independent saved-output review. The source remains a material candidate until then. Material activation also needs final source pins and reader regressions for the new persistent request/runtime joins. In particular, bind the recorded command's actual server script and its startup flags; the present reader checks project/package layout and recorded source hashes but does not check that script argument. The fixture reader should also validate its controller/manifest receipt bindings before treating copied saved data as independent evidence. These are saved-evidence checks, not changes to physics.

The proposed material comparison must retain the fresh isolated cached arm first, the persistent cached arm second, identical nine-point bisections, and the existing scalar-bit and rounded-row checks. A passing fixture alone cannot establish a speedup, full trajectory equality, or experimental Tc accuracy.
