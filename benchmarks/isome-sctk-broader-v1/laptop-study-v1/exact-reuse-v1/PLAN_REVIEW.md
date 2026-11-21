# Independent preflight review

21 November 2026. **PASS to execute the single bounded kernel-only qualification.**
Numerical equivalence is not yet established. This review ran no Julia or material calculation.

## Source and execution checks

All five `SOURCES.json` pins and all 46 reference-manifest pins passed independent hash checks.
The qualified supervisor identity also matched. `run_qualification.py` passed Python AST syntax checking.
The pinned native comparator remains unchanged in `EliashbergEq.jl`, scalar method at line 268.

The constructor calculates the same indexed coupling differences and sums as the native loop.
It stores each vector as a contiguous matrix column and copies the frequency vector.
It retains no caller-owned coupling array.
Each call keeps the native gap normalization and dot argument order.
It computes dynamic Coulomb subtraction into fresh scratch and retains the native final Z and gap updates.
There is no matrix multiplication, fast-math option, nonlinear solve, or source replacement in this path.

Vector versus matrix-column view dispatch could still affect floating-point reduction behavior.
The prospective bit-pattern tests, rather than source resemblance, must resolve that question.

## Qualification gate

The script compares both complete output vectors across three temperatures, four gap shapes, four ramp weights, and three mu values.
That gives 144 comparisons. It requires finite components and equal UInt64 representations, without a tolerance.
It also records output hashes and maximum absolute component errors.

Additional assertions check unchanged cache content, fresh output ownership, result-vector separation, and caller-input mutation.
They rebuild a changed coupling context and compare it against the corresponding native result.
They reject a nonuniform frequency grid and incorrect coupling or gap dimensions.
The source path itself reads the gap and cached arrays without modifying them.
These checks qualify the specified private cache API, not arbitrary externally mutated cache fields.

The runner requires three completed contexts and all 144 comparisons before marking success.
A partial measurement file cannot satisfy that completion gate.
Julia 1.10.10, the exact vendored module path, and one Julia and BLAS thread are checked before comparison.

## Bounds and interpretation

The runner uses the reviewed owned-process supervisor with the sleep-inclusive clock.
Its checked command budget is 180 seconds, with the existing cleanup and receipt limitations.
SIGINT and SIGTERM traverse the failed-receipt and process-group cleanup paths.
Existing destinations are rejected. Failures are preserved without an automatic retry.
Output uses the existing polled threshold below 64 MiB; it is not a filesystem quota.
RSS remains advisory and is measured as maximum individual-child RSS.

Cache construction time, allocated bytes, and retained array bytes are recorded separately.
Both function paths are warmed before five alternating rounds of ten calls per path.
These measurements can establish fixed-input function costs after compilation.
They cannot establish a material-run speedup, end-to-end installation cost, or full-solver equivalence.
No optimized material solve is approved by this preflight.
Obtain an independent saved-output review after this qualification attempt.

Reviewed source-manifest SHA256: `178f0efce356574e0073279fd60b409818f5e3c36ae5d2dbdb77771b5ef6843b`.

| File | Reviewed SHA256 |
|---|---|
| `PLAN.md` | `8e85273c953ff926d95f7481f04f061c0afe11114433bb6bc059a542283165e9` |
| `cached_kernel.jl` | `41a068880ecc588948ded629990eff901769d6c44684b9428c1696af090a014d` |
| `qualify.jl` | `ead67f9f9b3492f0d1b696386ef7294adb12ec72bd329fff9b3194a2bfb4d709` |
| `run_qualification.py` | `fa429f9f65f08003f65c13651bcd5e4ff1ab2ccbf9899254a33020f996940302` |
