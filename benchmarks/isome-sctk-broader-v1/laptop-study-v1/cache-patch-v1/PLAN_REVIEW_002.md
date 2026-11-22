# Independent revised preflight

HOLD pending one reproduced builder failure. The earlier provenance and empty-row findings are corrected. All 35 revised TEST_SOURCES entries match, both Python AST checks pass, and the shared public regression asserts nonempty native iteration rows. Test-time baseline and supervision helpers are now pinned before imports and inside the bounded preflight.

An independent temporary rebuild stopped at build_patch.py's upstream-test identity check. Current upstream-runtests.jl has 8,961 bytes and Git blob SHA1 3f23b87f97b5bbf4be4de5e9a300a0052f2ef90b. The builder requires 4ca62b402732b549a74de5a22acd5c53f5f6de5e. Removing exactly one final LF produces 8,960 bytes and that required blob identity. This is a serialization mismatch, not a solver defect.

Restore the canonical upstream test bytes and regenerate the candidate test file, patch and affected pins together. Then repeat the temporary rebuild and git-apply byte comparisons before the single generated Julia batch. Do not weaken the upstream hash check. No Julia ran and no candidate file was modified by this reviewer.
