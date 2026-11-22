# Independent v2 preflight review

GO for one externally bounded 60-second console-only smoke. This does not approve the native retry yet.

The reviewed SOURCES.json SHA256 is ed2d01ef2cbf24d90c6a535b658ee3e29ecba67ddf14fb1610f5953db5a6aa54. Independent checks verified all 83 source and evidence pins. Fifteen Python tests passed in 0.009 seconds. Four Python AST checks passed. The numerical reader is byte-identical to final v1. No Julia or material calculation ran during this review.

The v1 failure occurred before coupling construction or nonlinear iteration. The adapter omitted native printStartMessage after initOutputTable and formatTableHeader. This left the separator empty. Native heading formatting then requested a negative string repetition. The new shared helper restores the exact three-call native initialization sequence. The driver retains its original inputs, arrays, equations and solve call. This is the smallest coherent repair; changing formatting rules or physical inputs would not address the missing lifecycle step.

The smoke uses that same helper. It must reproduce the old error and print the corrected headings at 4.2 and 10 K. It checks unchanged arguments and arrays, and records zero nonlinear solves. Its saved receipt must join the actual command, PID, runtime, source hashes and cleanup. The runner checks these joins and preserves failed receipts. Root must supply the complete 60-second external bound, including imports and receipt tails.

After the actual smoke passes, independently review its saved evidence before native registration. Only then may the single proposed 800-second retry proceed, with two 380-second child reservations. The original 900-second allowance is not reset: 32.156923 seconds failed, plus at most 60 and 800 seconds, totals 892.156923 seconds. Preserve the v1 failure, all costs and the old source manifest. No further retry is covered.

This gate checks the repair and execution contract. It does not establish Julia syntax or successful initialization until the actual smoke runs. Physical validation remains HOLD. Any later native result concerns the fixed finite-equation diagnostic, not the paper's TiN transition, a full official CLI reproduction, or a final nonlinear-vector residual.

Root separately reports package build PASS and the unchanged metadata annotation typecheck failure. Those checks are not represented here as independently rerun repository-wide checks.
