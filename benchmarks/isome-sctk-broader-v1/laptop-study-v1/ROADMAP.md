# Public contribution roadmap

Accepted for execution on 21 November 2026.

## Objective

Help a researcher decide when an inexpensive superconductivity calculation is sufficient.
Measure when additional interaction information changes that decision.

## Milestones and gates

1. Define the first public deliverable.
   Return a model-labelled transition bracket, numerical status, cost, memory, and input provenance.
   Gate: a new user can distinguish calculation scope from physical prediction.
2. Package a real Nb reference calculation.
   Remove private paths. Pin inputs, code, and dependencies. Add independent saved-output checks.
   Gate: reproduce the specified accepted result after relocation, then on a separate machine.
   A synthetic kernel test alone does not pass this gate.
3. Measure and improve the dominant cost.
   Separate preparation, Z, operator actions, action count, verification, and temperature search.
   Gate: reduce complete verified-result cost with physical inputs and numerical criteria unchanged.
   Charge failures and warm-start preparation. Report regressions.
4. Complete focused Nb attribution.
   Restore exact retired inputs and resume saved D work before adding new material cases.
   Complete the frozen A/B/C/D brackets and controls with finite budgets.
   Gate: conditional interval contrasts pass their original checks.
5. Test an explicit user decision.
   Choose a temperature threshold before examining extension results.
   Compare cheap and detailed model decisions with interval bounds.
   Gate: identify where extra information changes a decision and where it does not.
6. Prepare a public release.
   Supply source, public inputs, outputs, tests, licenses, and a short tutorial.
   Gate: an independent user can reproduce the supported result without the retained workspace.
   Publishing and external communication require a separate explicit instruction.

## Execution order

Start with milestones 1–3.
Use a portable scalar IsoME Nb reference as the first physical entry point.
Label its assumed interaction model explicitly.
Then package the resolved SCTK calculation without claiming these models are identical.
Continue Nb attribution only within its own finite reviewed allowances.
Do not transfer the Al compute allowance to Nb.
The six-material native expansion remains paused.

## Claims and limits

Keep all original physics acceptance criteria unchanged.
Keep memory monitoring advisory under the currently approved policy.
Preserve unique results, frozen inputs, failed attempts, and checkpoints.
Use supervised batches shorter than 55 minutes.
No paid compute is authorized.

A portable reproduction supports a software contribution.
A verified cost reduction supports a methods contribution.
A decision-relevant model comparison could support a scientific benchmark paper.
No novelty claim follows from scope or implementation effort alone.

## Local progress on 21 November 2026

The scalar real-input reference passed relocation on this Mac.
The original and exact-reuse paths passed one matched full-bracket comparison.
Complete runner time fell from 272.15 to 104.36 seconds.
Peak sampled memory rose from 1.15 to 1.56 GiB.
See [the result and limits](matched-reuse-v1/RESULTS.md).

This passes a local cost-reduction test for the specified scalar model.
It does not complete the clean-machine gate or the resolved Nb interaction study.
Next, check installation on a second host and qualify process-startup amortization.
Keep independent physical starts and the original numerical acceptance criteria.

A second, separate local pair tested reuse of one Julia process.
It reduced cached arm time from 105.91 to 47.98 seconds.
Independent review accepted matching outputs and fresh state at every temperature.
See [the persistent worker result](persistent-v1/RESULTS.md).
Do not combine ratios from separate pairs into a matched three-way claim.
The next gate is clean installation and a current-upstream audit before further micro-optimization.

A fresh-depot installation and load check now passed on the same Mac.
It took 91.68 seconds and excluded runtime installation and a second host.
The pinned current upstream source declares version 2.0.0.
Its scalar path retains the repeated work targeted by the cache.
Its changed interfaces require a separate adapter and numerical qualification.
The earlier measured speedups do not establish a speedup over this current source.
See [the installation and source audit](installation-audit-v1/RESULTS.md).
Next, qualify the scalar cache against current source before a current-version performance claim.

The current-version scalar qualification and matched pair now pass saved-data checks.
All 144 full-vector kernel cases match bitwise.
Both current-version arms return 15.4375–15.53125 K with identical scalar bits and printed rows.
The cached arm takes 100.57 seconds versus 433.96 seconds in this one fixed-order pair.
Peak sampled memory rises from 2.192 to 2.476 GiB.
The current parser and mixing differ from the earlier v1 implementation.
Do not attribute their changed bracket to the cache or compare the versions as identical models.
See [the current-version result](current-scalar-v1/RESULTS.md).
The next deliverable is a small current-upstream patch and a portable tutorial package.
Fresh current-version installation, checkout-path portability, redistribution rights,
and another host remain release gates.

The checked decision interface now supports the qualified Nb scalar profile.
It rejects unsupported conventions and requires the complete saved-run receipt.
A fresh pair repeated the bracket and recorded 430.945 versus 100.075 seconds.
The interface returns above, below, or unresolved for a selected temperature.
See [the interface study](decision-contract-v1/RESULTS.md).
The known challenge tests refusal requirements; it does not demonstrate agent benefit.
Held-out cases and a same-agent official-tool baseline remain necessary.
The broader interaction benchmark and six-material native study are not complete.

The independent scalar derivative qualification now passes 16 cases.
Seven Nb linearized searches passed saved-data review and finite numerical controls.
The baseline instability bracket overlaps the old operational nonlinear bracket.
Assumed Coulomb sensitivity remains separate from numerical resolution.
See [the reliability study](reliability-v1/RESULTS.md).
The next bounded panel compares Allen–Dynes and linearized ME on public spectral inputs.
Those four inputs were previously exposed; they are not scientific holdouts.

The bounded critique-response study is complete and independently reviewed at the study level.
The four-material panel made 48 case attempts and retained all unresolved outcomes.
Its fixed screens showed no added ME decision value on the 22 qualified comparable rows.
A separate V3Si higher-cutoff follow-up passed; original failed controls remain unchanged.
The format-based input checker admits five public files without a material whitelist.
This checks declared semantics, not physical normalization or transition accuracy.
See [the critique-response report](critique-response-v1/RESULTS.md).
The next scientific gate is a prospectively selected decision task near a method disagreement.
A same-task official-tool comparison and a clean second host remain required before release.
Do not resume the broad native programme merely to increase the material count.

A separate prospective TiN test now covers a second public producer.
All 12 searches passed finite controls; all 8 comparisons at the fixed screens agree with AD.
The physical temperature interpretation remains HOLD: the paper's approximate 9 K
parameter does not match the assumed-Coulomb ME envelope. No tuning was done.
Two pinned native nonlinear calls agree with the matched linearized sides, not a full Tc bracket.
Our native adapter's omitted console initializer caused the first attempt to fail.
The failed version is retained; real console regression and the separately registered retry passed.
See [the new-input result](tin-screen-v1/RESULTS.md) and [native diagnostic](tin-native-screen-v2/RESULTS.md).
Stop adding TiN cases. The next contribution gate is portable use of an already qualified case
and a same-task official-tool workflow comparison. Do not claim physical discovery or agent benefit.


The real Nb task now passes same-Mac source relocation with independent review.
The 40-file source bundle is 493901 bytes. A copied dependency store was reused.
Fresh qualification passed 144 kernel-vector cases bitwise.
Both routines exactly repeated the saved nine-point scalar and printed-row records.
The operational bracket remains 15.4375–15.53125 K.
The interface and direct saved reader agree at all three frozen thresholds.
One fixed-order pair took 445.38 seconds original and 101.90 seconds cached.
The two numerical phases, including fresh qualification, total 599.64 seconds.
See [the portable workflow result](portable-nb-v1/RESULTS.md).
This closes relocation on the same Mac, not a fresh second host or agent-benefit test.
A public package still needs verified input rights and a fresh second-host run.
Prepare the narrow cache patch before further physics expansion. Do not publish automatically.
The full six-material native programme remains paused with all checkpoints preserved.


A private opt-in scalar cache patch now has a deterministic six-file patch and generated tests.
The default kernel remains unchanged. Unsupported explicit requests are rejected.
One bounded native batch passed 964 grouped assertions plus three runtime assertions.
It completed in 36.50 seconds, with about 1.68 GiB sampled descendant RSS.
Independent review accepted exact kernel vectors, iteration rows, routing and cleanup.
All generated native fixtures used hot termination; cold convergence remains a test gap.
See [the patch qualification](cache-patch-v1/RESULTS.md).
Before submission, add a generated cold case, qualify the integrated Nb pair and the
applicable upstream suite, and obtain a fresh second-host result. No connected host is available.
No patch or issue was sent. The six-material native campaign stays paused.

A separate generated cold confirmation now addresses the first test's coverage gap.
It passed 48 grouped assertions plus runtime checks at 2 K and 3 K in 31.10 seconds.
Production source is unchanged. Both new batches ran once with no parameter adjustment.
Use the [seven-file patch](cache-patch-v1/cold-confirmation-v1/scalar-cache-with-cold.patch)
for the next review. Integrated Nb, full applicable suite and second-host gates remain open.

The integrated native Nb pair now passes the public whole-study saved-data check.
Both arms call the same native solver, with the cache flag off and on.
All nine scalar-bit, iteration-count and printed-row records match the known reference.
The operational bracket remains 15.4375–15.53125 K.
The uncached arm took 425.41 seconds; cached took 101.09 seconds.
This is one fixed-order comparison, not a general speed claim.
Peak sampled arm memory was 2.12 and 2.39 GiB. All limits stayed unchanged.
The lossless archive preserves all 102 raw evidence files in about 0.95 MiB.
See [the integrated result](integrated-nb-v1/RESULTS.md).
Independent final review passed. The full applicable upstream suite and fresh
second host remain open. Public file metadata is available for the suite; payload
validation and a bounded capacity plan must precede more numerical work.
Keep the six-material native campaign paused. No publication or outreach is authorized.

The next released-suite gate is prepared with independent source review.
It keeps the byte-exact six active tests and all three pinned public Nb files.
Eight reader tests, three syntax checks and 60 pins passed.
No suite calculation ran: host free disk is below the unchanged 1 GiB floor.
The existing process tests must pass after real space recovery before launch.
See [the suite preparation status](upstream-suite-v1/STATUS.md).
Keep baseline-first ordering and independent saved review before the patched default.
