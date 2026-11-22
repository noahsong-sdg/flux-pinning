# Independent generated cold-branch review

PASS. This adds generated cold-convergence coverage to the earlier all-hot qualification. It does not establish a new physical Tc result or performance measurement. No Julia ran during this review.

All 33 source/evidence pins remain unchanged. Every production source file is byte-identical to the completed first candidate. The reviewed seven-file patch remains 18d238321fb871cfdd7fa99199cdd2d55664ef6e4bea3d57f277245801a138ac. Only generated tests differ from the first patch.

The actual console reports 24 passing assertions for default versus opt-in, and 24 for default versus the pinned original. Three top-level runtime assertions also completed. Each native call must return a finite gap above the unchanged threshold, print explicit convergence, reject small-gap termination and retain nonempty iteration rows. Scalar bits and retained rows must match exactly.

The saved log has four convergence messages at 2 K and four at 3 K, covering all eight calls across both comparisons. It contains 352 numeric iteration rows. No small-gap termination, nonconvergence, test error or warning was found. COLD_TESTS_PASSED appears once. These observations close the specific cold-branch coverage gap identified in the first review. They do not extend testing to all approximation modes or the full released physical suite.

The supervisor records the exact candidate Julia command, accepted=true, returncode=0 and cleanup_verified=true. The completed runtime assertions bind Julia 1.10.10, one Julia/BLAS thread and the candidate package path. A fresh ps check found PID 18986 absent. Elapsed time was 31.1006520833 seconds, below 180. Output before receipt was 21,594 bytes. Advisory sampled descendant RSS peaked at 1,325,858,816 bytes over 114 samples, with no errors. This is test-batch memory, not an enforced quota or speedup measurement.

Evidence SHA256:

- TEST_SOURCES.json: 2b0013c923bb4eb88c14d7b4817f98231b80fd82b3b19217dba47da73538cdf4
- test-001/supervisor/HOST.json: ae4256e020d68a05823888bea60624cf18066a91e049674d7b10ed0a8a738681
- test-001/supervisor/console.log: aca84d2c00819a30fe5fcb7804298c1d0af9e8e6f6f9241f4cfe65aee62589db

The first batch and its limited review remain intact. No retuning, repeated attempt, physical input, full Nb calculation or publication is approved by this review.
