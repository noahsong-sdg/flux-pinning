# Independent reset-fixture result review

PASS for the kernel-free request-reset qualification. No Julia code or material solve was run by this reviewer.

The independent saved-reader command `python3 -B read_results.py qualification-001 --fixture` accepted all three requests. Their temperatures are 10, 16, and 10 K. All use PID 87960. Request digests, sequence numbers, destination paths, entrypoint flags and source identities, runtime records, generated solver bytes, parser bindings, package file hashes, and completion markers pass the reader.

The fixture records fresh arguments, material values, and console state before its mutations. It changes mu to -123, the iteration allowance to 1, the mutable coupling array, and console state. The repeated 10 K snapshots agree. Each new request has unpoisoned console state and coupling values. The frequency grid is read only because the native parser returns an immutable range. No cached kernel or nonlinear solver is called by the callback.

The outer result took 9.568200792 seconds. The session took 9.508039167 seconds, including startup of 7.552796667 seconds. Point times were 9.214054666, 0.109922833, and 0.113521458 seconds. All satisfy the 30-second point and 180-second checked arm limits. Output before the outer receipt was 7829630 bytes, below 64 MiB.

Individual-child high-water was 863059968 bytes. Peak sampled descendant RSS was 966328320 bytes across 36 samples, with no observation errors. Memory remained advisory. Cleanup records the qualified Darwin zombie-only census outcome, `permission_denied_but_no_live_group_members`.

Independent offline verification passed all 13 tests in 0.742 seconds and all five Python AST checks. These tests include relocated real saved-fixture acceptance; changed entrypoint, flags, manifest, controller, completion and console-state rejection; and the six process-control tests. All 51 archive files match their recorded hashes and preserved original copies.

The final source manifest adds only `test_saved_reader.py` to the manifest used by the fixture. Server, session, reader, and physical source bytes are unchanged. Final `SOURCES.json` SHA is `83c78436c6be0e83a79c262ede92b9758057fa19a70b9a101ccbdaf5965cfb37`.

Evidence: [outer result](qualification-001/RESULT.json), SHA `d1ed21985e955994635026e8de888794bb0e79844b94076d327f26561e10a3d6`; [session result](qualification-001/fixture/RESULT.json), SHA `51dac64fa9decb39800e8e68b14e224ead207e651cb26efc9f5c50adbd5dc06c`; [saved audit](qualification-001/AUDIT.json); [archive manifest](qualification-001/ARCHIVE.json).

This qualifies the tested reset protocol. It does not establish the future material bracket, full nonlinear trajectory equality, experimental Tc accuracy, or a performance improvement.
