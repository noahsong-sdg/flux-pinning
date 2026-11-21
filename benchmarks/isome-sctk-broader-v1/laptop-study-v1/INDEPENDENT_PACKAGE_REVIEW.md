# Independent package review

Review date: 21 November 2026. Scope: reports, source provenance, saved synthetic outputs, and bounded Python tests. No Fortran rebuild or material simulation ran during this review. No production source, result, plan or state changed.

## Decision

**Saved synthetic relocation evidence: PASS. Portable runner hard-limit assurance: HOLD for narrow corrections.** The reports correctly limit the new result to a synthetic macOS fixture. They do not establish Tc reproduction, production speedup, Linux support or another laptop's compatibility. The completed physical Nb comparison remains a separate result.

## Checks run and evidence

- `python3 -B -m unittest -v test_run.py`: **5 tests passed**, 0.627 seconds. Tests cover changed sources, mismatched payloads, command failure, one-child timeout cleanup and existing output protection.
- `verify_sources()`: all **11 Fortran sources** and `COPYING` match the bundled manifest. Each source also matches its recorded retained origin. Those absolute origins are provenance; the runner uses only package-relative sources.
- Offline payload checks: **four files**, each **1,212,928 bytes**, all SHA-256 `389b2bc8c9e55e1d071813f06fe1ab9a2e0baf051545525255f18e70940a7339`. The source-manifest hash matches saved RESULT.
- Saved RESULT records **7 compiler/build commands plus 4 numerical runs**, 11 invocations total. Whole recorded build/run interval: **3.40781758306548 s**. Individual-child high-water RSS: **71,155,712 bytes**. This includes compiler children; it is not simultaneous process-tree memory or full material-solver memory. Output before receipt: **7,558,174 bytes**.
- All **24 local links** in the six top-level Markdown documents resolve. External literature was spot-checked against the primary Tsutsumi, Davydov and IsoME papers; this was not an exhaustive bibliographic or novelty review.
- A mocked immediate-success child with an already-expired deadline was launched and accepted by `bounded()`. This reproduces the deadline-boundary gap without compilation or numerical work.

## Required corrections

### 1. Enforce the stated complete deadline

`bounded()` checks time only while `poll()` reports a live child. It does not reject an expired deadline before launch or check time after a quick exit. Final payload/source verification and result serialization have no independent timeout. Initial source verification occurs before the recorded start.

In simple terms, a late command can start, and work after the last child can exceed the advertised total limit. The saved 3.41-second run remains comfortably within its limit; the general runner guarantee is incomplete.

Use one absolute clock for the defined qualification interval. Reject before each launch and after each command. Bound final verification, with an explicit closeout reserve. Add expired-admission and final-verification-overrun regressions. Keep this a runner-only correction; no kernel math or material criterion needs to change.

### 2. Preserve owned-process identity during cleanup

`poll()` reaps the direct child. The `finally` block then calls `killpg(child.pid)` even after normal completion. Once the leader is reaped, that number no longer proves ownership; a narrow PID/group reuse race exists. The current timeout test checks only a direct child, not early leader exit with a descendant.

Keep a provably owned group leader until group cleanup, or reuse an already qualified ownership mechanism. Add an early-exit/descendant fixture and a no-signal-after-ownership-loss fixture. Do not signal an unrelated group. This is an operational safety boundary, not a scientific change.

### 3. State the output boundary precisely

The 64 MiB check samples logical file sizes during polling and after commands. A child can overshoot between samples. Final RESULT is excluded from `output_bytes_before_receipt`. The saved output fits comfortably, but “hard 64 MiB output cap” is stronger than this implementation proves.

Either reserve a bounded receipt tail and enforce the intended complete output domain, or label this a sampled output stop with possible overshoot. Add a harmless disk-growth failure regression. Do not silently substitute this qualification policy for production disk admission.

## Minimal report edits

- In `NUMERICAL_RELIABILITY_REPORT.md`, say **11 invocations: 7 compiler/build commands and 4 fixture runs**. The RESULT `commands` array itself has seven entries.
- Replace the statement that actual Mac sleep/resume validation remains uncompleted. The saved `ROOT_STAGE0007_POWER_EVENTS_001.json` exists and rehashes to `451531ee248deb2a10529f67aab9d50007ae5bea8163d1dd45f88381a094fc3e`. It documents actual clamshell sleep and wake during the failed Al action. Distinguish that observed incident from a controlled sleep/recovery test, if the latter remains unperformed.
- Split one seven-sentence paragraph in `LAPTOP_COMPUTE_REPORT.md`, and the eight- and seven-sentence paragraphs in `NB_INTERACTION_REPORT.md`. The simple prose check found no sentence above 25 words. This is a heuristic STE-style check, not formal vocabulary certification.
- In the literature table, replace “our four missing matched endpoint calculations” with “the unfinished matched four-arm calculation.” A is complete; missing B/C/D brackets require more than four endpoint calculations.
- Prefer “four completed fixture runs with identical payloads” over “four serial/parallel comparisons”: there is one serial reference and three parallel variants.

The Nb input count, declared 1,452,686,099 bytes, D4 residuals, finite allowance and unresolved attribution match the readiness report. Interval subtraction 7.41875–7.575 K is correct. Bare mu, cutoff conversion, model mismatch and unknown upstream costs remain explicit. The literature does not make this study a novel mechanism discovery.

## Provenance and limits

The manifest binds the included source and license. Attribution names the SCTK revision and local adapters. The new Python runner/tests are not included in that Fortran manifest; record their hashes in the final package seal. Retain the successful result when correcting the runner, and qualify the corrected runner separately. No full material or general portability approval follows from this review.

Primary spot checks: [Tsutsumi](https://arxiv.org/html/2010.06796), [Davydov](https://arxiv.org/html/2007.12886), [IsoME](https://arxiv.org/html/2503.03559v2).
