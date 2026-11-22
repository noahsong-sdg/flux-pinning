# Independent input-semantics review — final PASS

The two prior findings are fixed in `admit.py` SHA256 `d6960363c1becdba5fdb555e7532e62c2a7caaaaab72a5781993573b869314f1`. Ordered anchored headers now establish the supported leading columns; wrong-order THz and prefixed-column QE regressions refuse. Only the first two numeric fields are parsed, so unused DOS/PhDOS content cannot change admission. These are the smallest interpretation fixes: they enforce the declared formats without adding unit guesses, material whitelists or numerical preprocessing.

Independent final verification: **6 tests passed** (0.007 s), **3 syntax checks passed**, and `evaluate.py` admitted all five registered spectra and refused actual SOC-Pb without explicit clipping. Evaluation took 0.001613 s; complete recorded test/evaluation/pin check took 0.053862 s. Output equals root's saved `RESULTS.json` in every field except measured elapsed time. All five raw payload hashes and all sealed source/manifest hashes were verified before and after and remained unchanged.

Receipt: `INDEPENDENT_REVIEW_002.json`, SHA256 `2b9c1c24bff5204c5d9e2e5342fbb12bb9d9566d71956a334c2f1fa8cd952ab0`; actual log `INDEPENDENT_TESTS_002.log`; actual independent evaluation `INDEPENDENT_EVALUATION_002.json`. Original initial review is retained as `REVIEW_001.md`, and the original counterexamples remain in `INDEPENDENT_ADVERSARIAL_001.json`. No raw data, production source, physics state or solver execution was changed by this review.

Approval is limited to structural and declared-unit admission for the two supported source formats. Normalization is declared, not certified; TiN is a separately registered, inspected, distinct-repository input, not a blinded experiment or accuracy validation. No Tc result or arbitrary-material solver qualification follows.

## Initial review and resolved findings (historical)

# Independent input-semantics review

**Hold final admission approval pending the narrow header fix.** The four existing unittest methods independently passed under `/opt/homebrew/Caskroom/miniconda/base/bin/python3.13 -E -B -S -m unittest -v test_admit` (0.006 s). These tests execute the five existing inputs read-only; all five pass, including TiN (1000 rows) and explicitly clipped SOC-Pb (one negative ordinate). A separate actual-file SOC-Pb manifest with `negative_policy=reject` was independently refused. No solver, network, raw-source mutation or Tc result was involved.

## Required corrections

1. **Header checks do not establish column order.** `admit.py` accepts `# a^2F E (THz) PhDOS` and `# DOS[Ry], Frequency[Ry], a2F`, then interprets column one as frequency and column two as alpha2F. Verified counterexamples are retained in `INDEPENDENT_ADVERSARIAL_001.json` (SHA256 `8f89bf344fca18880582162d03ce91cb5b2e8a1aabec447d697c51b36d5e0b4f`). Substring membership locates names anywhere in the header; in plain terms, the right labels in the wrong order are mistaken for the supported layout. Anchor the two explicitly supported ordered header prefixes and add wrong-order/prefixed-column regressions. This directly fixes the interpretation boundary without adding formats or heuristic unit inference.
2. **Unselected columns are parsed despite the stated two-column contract.** The numeric loop converts every token and rejects nonfinite values in unused DOS/PhDOS columns. Parse and validate only the first two selected columns, or explicitly preregister a stricter all-column requirement before evaluation. The first option matches the stated scope and the retained IsoME selected-column conversion path. Add a regression proving unused trailing text/nonfinite values cannot alter the admitted selected spectrum.

## Verified numerical and provenance scope

- Source bytes are SHA256-checked before parsing; finite, nonnegative, strictly increasing selected frequencies, conversion overflow, zero-energy/nonzero-alpha mismatch, insufficient support and explicit negative policy are enforced. Wrong manifest version (including bool), units, hash and normalization declaration are tested.
- Energy factors exactly match retained IsoME `src/IsoME.jl` constants: Ry→meV `13605.662285137`; THz→meV `4.13566553853599`. The latter is the frozen implementation constant, not a newly certified physical-constant update. The retained `ReadIn.jl` converts frequency only and selects an alpha2F column. Amplitude is unchanged except explicitly declared negative clipping.
- The normalization string is a declaration, not evidence certifying producer normalization. URL syntax and payload hash establish declared identity, not authenticity or physical correctness.
- TiN is separately registered at immutable qnngroup/proj-KE-solver commit `5b6bd747f80016da5ccd51db73c110a8ecc6abf6`; its retained local payload SHA is `291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd`. Its header declares THz/alpha2F/PhDOS, unlike the QE Ry panel. The prior `TIN_INPUT_SEMANTICS.md` explicitly recommends a separate prospective input check. Different producer/repository provenance is supported; experimental accuracy, statistical independence, unseen-label generalization and blinded evaluation are not established. PLAN correctly disclaims those claims.
- Five inspected files passing would demonstrate support for the two declared formats and selected conventions. It would not establish arbitrary-format compatibility, a new material solver qualification, Tc prediction or physical validity.

Source reviewed: `admit.py` SHA256 `7641ccab8180e5d3e9f33c84809ebe513644d565fd2e4a82812af09e96428836`. Review and adversarial receipt are append-only reviewer outputs; original source/manifests/raw files were not edited.
