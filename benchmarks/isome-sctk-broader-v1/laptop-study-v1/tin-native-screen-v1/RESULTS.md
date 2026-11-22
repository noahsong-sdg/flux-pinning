# First TiN native diagnostic: adapter failure

Status: failed execution. No physical result was produced.

The first 4.2 K child exited with code one before any gap iteration.
The 10 K child did not start. The complete unit used 32.157 seconds.
All original source pins and failed output files remain preserved.

## Cause

The adapter called initOutputTable and formatTableHeader.
It omitted printStartMessage, which the native InputParser normally calls next.
That function initializes console.partingLine.

The unchanged solver uses that separator to center its temperature heading.
The empty separator produced a negative repeat count in WriteOutput.jl:272.
The saved stack trace reports ArgumentError: cannot repeat a string minus eight times.
The failure occurred at the heading, before native Matsubara-kernel construction or gap iteration.

In simple terms, the adapter skipped a required setup step for the solver's text output.
This is our adapter error. It is not evidence of a physical disagreement or an upstream equation bug.

## Fix and bounded next test

Use the native printStartMessage call before solve_eliashberg.
This preserves the normal initialization path without manually copying separator logic
or changing the native solver.
The correction belongs in a separate version. Do not edit this failed version.

A real native regression must first reproduce the empty-separator exception,
then show that the normal initialization permits both registered temperature headings.
It must not run gap iterations.
Only a passed regression and independent source review can admit the separate retry.

The original 900-second active ceiling remains unchanged.
Allow at most 60 seconds for the regression and 800 seconds for the retry unit.
Together with this failure, the maximum is 892.157 seconds.
The retry keeps both temperatures, spectra, Coulomb values and physics tolerances unchanged.
No further automatic retry is allowed.

Read [the failed console](result-001/point-0/console.log) and [execution receipt](result-001/PROCESS.json).
Physical TiN validation remains on hold for the separate source-model discrepancy.
