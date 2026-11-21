# Independent qualification preflight

Decision: **GO for one bounded parser/kernel qualification only. Material execution remains HOLD pending saved qualification review.**

Reviewed source manifest SHA256: `3bcd2154199209192840a57d9f9b4d1d2ce89ebd4bc6efcccd9004cc6aa53330` (32 pins).

The new baseline uses pinned IsoME 2.0.0 commit `9a203166ac1f65973545c58b10f42a86d5cd46ad`. Native v2 spectrum preprocessing and mixing remain intact. The explicit minimum iteration setting is 15. This is a prospective v2 comparison; it does not amend the older v1 bracket or performance evidence.

The qualified entry calls fresh parser checks and the 144-case kernel matrix. It does not call either nonlinear solver. The cache is byte-identical to the earlier qualified cache. The separate nonlinear function uses three literal source edits, and the saved reader reconstructs those edits independently.

Initial review found missing bit/hash helpers copied outside the old qualification function. Restoring those exact helpers fixes the impending undefined-name failure. Review also found that a new marker could reset an expired point deadline. The corrected loop checks the old deadline before processing any marker. Its actual fake-worker regression rejects the late transition and preserves a failed process receipt with owned cleanup.

The reader now checks the generated body, process success/PID, startup flags, runtime identity, and current source pins. Qualification requires all 144 unique finite full-vector comparisons to match bitwise, fresh parser state, and the ownership/context tests. Source checks and output receipts remain distinct from physical acceptance.

Independent checks: `python3 -B -m unittest -v test_current` passed all seven tests in 0.261 seconds. Three Python files passed AST parsing. All 32 source pins passed. The environment retains the old transitive dependency entries; only IsoME's manifest entry changes. Parent reports four Julia `Meta.parseall` syntax checks passed; I did not execute Julia or independently repeat those checks.

Approved scope: one qualification with the registered 180-second checked budget, 64 MiB polled output threshold, 1 GiB free-space reserve, and advisory memory observation. Preflight and receipt/cleanup tails are not a hard whole-process deadline guarantee. No material solve, speedup, transition bracket, or new physical result is approved by this receipt.

Before material approval, inspect actual qualification source/runtime/process joins and all comparisons. Add saved-reader negative fixtures for the new generated-source and process bindings. No historical v1 bracket or iteration sequence may substitute for the native-v2 result.
