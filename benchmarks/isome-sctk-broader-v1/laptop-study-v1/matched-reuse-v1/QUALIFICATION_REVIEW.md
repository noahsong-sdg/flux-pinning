# Independent 4 K qualification review

21 November 2026. **PASS for the saved kernel-only qualification attempt 002.**
No numerical test was rerun during this review.

The saved source map matches `SOURCES_QUALIFICATION_002.json`.
The loader, cache, and numerical qualifier are unchanged in the final material candidate.
All copied package payload hashes and the supervisor identity passed independent checks.
The generated solver matches the pinned 313-line function with exactly the three reviewed substitutions.

The saved result contains all 48 unique combinations of four gap shapes, four Coulomb weights, and three mu values.
Each record has matching complete-output hashes.
The sealed qualifier checks finite full vectors and equal UInt64 representations before recording a result.
It performs no nonlinear solve. Full response vectors were not exported for an independent numerical replay.

The grid has 4,157 frequencies at 4 K, with cutoff 9,000 meV and mu_ME 0.2908080928150608.
Julia is 1.10.10, with one Julia and BLAS thread.
Retained cache arrays occupy 276,523,640 bytes, exactly matching the recorded matrix and vector dimensions.
The command took 10.749875417 seconds; the recorded interval was 10.774440292 seconds.
Final output, including copied sources and the receipt, occupies 15,546,743 bytes.
The receipt records the qualified zombie-only cleanup outcome.
Maximum individual-child RSS was 1,521,500,160 bytes, or 1,451.02 MiB. Memory remained advisory.

This extends the finite kernel gate to the bracket's largest grid.
It does not establish nonlinear trajectory equivalence, a material speedup, or general input equivalence.
Failed attempt 001 remains separate evidence and cost; attempt 002 does not replace it.

Evidence SHA256:

- `qualification-002/RESULT.json`: `1a3e7125021778357877fc3a23533c2c8643becd15f1ad9012db3233f0e52ae7`.
- `qualification-002/qualification/QUALIFICATION.toml`: `1a850727f3f96156c9dcd6c38351b40afd1a76ae1cbaa403dd813f22bdbd5643`.
- `qualification-002/qualification/generated_solver.jl`: `e3ca0ed1e029df87d779a38bbb02237044ece9e4bdee655a0e94c3aad332cace`.
