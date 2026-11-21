# Numerical reliability in the superconductivity benchmark

Technical report and article draft. 21 November 2026. Not published.

## Main finding

We encountered numerical convergence limits and software integration failures.
These are different failure classes.
Neither class proves that a published physical model is wrong.

The original Nb comparison passed its registered numerical checks.
Its physical models still differ.
The expanded interaction and material study remains incomplete.
A saved trial estimate is not an accepted transition temperature.

## What the calculation does

The gap describes superconducting pairing across electron states.
Near a continuous transition, the gap is small.
A linearized gap operator describes its initial response:

    A(T) v = eta v

T is temperature.
v is a trial gap shape.
eta is the response eigenvalue.
A transition candidate occurs where the relevant pairing mode crosses eta = 1.

This statement applies to the specified linearized normal-state instability.
It is not a free-energy proof of the globally stable phase.

Our operator comes from the derivative of the native finite-temperature gap map at zero gap.
The native code's nonlinear result and our linearized extraction use different procedures.
Agreement at the reported temperature resolution supports this particular comparison.
It does not prove equivalence for every branch or material.

## Why a small solver error can be misleading

We store a limited set of trial vectors in a basis Q.
The large operator acts on those vectors to produce A Q.
The reduced matrix Q-transpose A Q is much smaller than A.
Its eigenproblem is inexpensive.

A small reduced residual means that the reduced problem is solved accurately.
It does not show that the trial basis captures the full response.
The omitted component can remain large:

    full defect = A v − eta v

The full-space relative residual measures this defect against the registered normalization.
The exact calculation and normalization remain in the saved verifier.
This report does not substitute a new stopping formula.
The registered full residual limit remains 1e-10.
The eigenvalue-change limit remains 1e-8.

In simple terms, a solver can answer its small internal question correctly while missing part of the large question.
That is why we check the full operator response.

The saved D4 starts have similar eigenvalues near 1.753.
Their last checked full residuals are about 4.6e-5 and 4.4e-5.
Both still fail the fixed residual limit.
The recorded stability and higher-mode checks also prevent acceptance.
The correct result is “unresolved,” not “converged because both numbers agree.”
[Evidence: independent D4 audit](INDEPENDENT_READINESS.md).

## Selecting the physical mode

An accurate eigenpair can still be the wrong mode for the registered question.
Our checks also inspect phase structure, independent starts, and represented higher modes.
A phase pattern describes the relative signs of the gap across relevant states.
An unresolved competing positive mode prevents the registered acceptance.

A global sign change of an eigenvector has no physical effect.
Relative signs across states can matter.
The verifier must distinguish these two situations.
A fixed vector normalization removes arbitrary amplitude from the eigenproblem.
It does not set the physical low-temperature gap amplitude.

Passing these checks supports the selected normal-state instability within the tested discretization.
It does not prove that no unrepresented branch exists in every larger basis.
Mesh and frequency-quadrature controls remain separate checks.

## Reliability issues and fixes

| Issue | Technical cause | Simple explanation | Fix or required action | Why this action |
|---|---|---|---|---|
| Reduced convergence without full convergence | Projection omits response components outside the trial space. | The small problem looks solved before the full problem is solved. | Retain fresh full actions, full residuals, and basis expansion. | More reduced iterations cannot certify the omitted component. |
| Reusing Z from another context | Z depends on temperature, interaction flags, inputs, and resolution. | A correction from one model can be attached to another model. | Bind prepared Z to its complete calculation context. Reject stale or cross-arm files. | Silent reuse changes the requested equations. |
| SF-off input handling in an early adapter | The released file has both C and S records, even if only C is retained physically. | Ignoring an interaction does not remove its record from the file. | Validate both raw records, then apply the requested physical selection. | Permissive trailing-byte handling would conceal malformed input. |
| Missing audit module in a saved Al check | The audit process did not have its required import path. | The check could not start, although numerical output existed. | Use the reviewed versioned import-path correction and rerun the saved-data audit. | Rerunning the expensive physics action would not fix a Python import. |
| Deadline crossed during Mac sleep | Sleep interrupted useful execution while the continuous deadline advanced. | The reserved wall time expired before useful work finished. | Preserve failed work and use qualified cancellation and restart accounting. | Ignoring sleep would weaken the supervised batch boundary. |
| Host-specific qualification paths | The prototype names private compiler and BLAS locations. | Another machine cannot find those files. | Bundle source identities and select explicit system build dependencies. | A movable test package is smaller than copying a VM image. |

The adapter, import, and prototype-path issues concern our integration code.
They are not evidence of an upstream SCTK physical error.
An earlier controlled test used process suspension as authorized.
Later power-event evidence records an actual Mac sleep and wake during Al stage 7.
The event validates the observed interruption, not every controlled sleep/recovery path.

## Floating-point and platform effects

Mathematically equal expressions need not produce identical floating-point results.
Changing summation order, BLAS, or compiler optimization can alter rounding.
An exact cache should reuse a value only when the full required context matches.
Threaded code also requires separate mutable cache state or safe synchronization.

Our portable test retains serial downstream BLAS accumulation.
It compares the saved serial and parallel pair implementations.
It tests changed temperature, kernel, and quadrature contexts.
It also tests cache collisions and a short final tile.

All four portable payloads were identical within the tested macOS build.
Their SHA-256 is:

    389b2bc8c9e55e1d071813f06fe1ab9a2e0baf051545525255f18e70940a7339

The older private-BLAS fixture had another hash.
The new package uses Accelerate instead.
We did not isolate the cause of that cross-build difference.
We therefore claim within-build equivalence only.

A different hash alone does not establish a physical error.
A separate cross-build tolerance test would be needed to quantify its effect.

## Numerical error is not physical uncertainty

A narrow temperature bracket gives search resolution.
A small eigenpair residual gives algebraic convergence evidence.
Neither gives an experimental confidence interval.
Neither includes uncertainty in the released interactions or the model approximation.

Near a regular crossing, an eigenvalue perturbation produces approximately:

    change in T_c ≈ − change in eta / (d eta / d T)

This is a local sensitivity relation.
It requires a resolved crossing and a nonzero local slope.
For a non-normal operator, a residual alone is not an eigenvalue error bound.
Do not use this equation to convert our residual into an unsupported temperature uncertainty.

Mesh and quadrature changes test discretization sensitivity.
Interaction changes test model sensitivity.
Comparison with experiment tests a broader prediction, including the input assumptions.
Keep all three kinds of evidence separate.

## Correction to the new qualification runner

Independent review found that the first runner checked time only while a child was running.
An expired deadline could therefore admit a new command.
Final verification also ran outside that check.
The numerical payload was valid, but the supervisor boundary was incomplete.

The corrected runner checks time before launch, after exit, and around final verification.
It retains the process-group leader until cleanup finishes.
This prevents reuse of its process identifier before a group signal.
On Darwin, an exited zombie-only group can reject that signal.

A bounded process census must confirm no live group member before that error can be ignored.
A failed or malformed census remains a cleanup failure.
The cleanup wait has a separate two-second bound.

This change corrects the supervisor without changing the numerical code.
A separate VM or guardian process would add unnecessary setup for this small standalone test.
Thirteen regression tests pass, including live descendants and cleanup failures.
The final relocated rebuild gives the same payload as both preserved earlier attempts.

## Earlier project: a separate upstream finding

The earlier flux-pinning work identified a released current-pairing bug in an evaluator.
That bug can associate a calculated voltage with the wrong current during refinement.
It does not establish that the published improvement came from that bug.

The pyTDGL finding concerned full-capacity scalar-buffer serialization.
Our very large save interval amplified the storage cost.
That finding is not a demonstrated voltage-physics bug.
Keep these two findings separate from the current SCTK convergence issues.
[Evidence and deferred reporting limits](../../paper-reproduction/UPSTREAM_FOLLOWUPS.md).
No issue, PR, or message was sent during this work.

## Checks completed for the new package

The source package was copied into a new temporary directory.
The build used GNU Fortran 16.2.0 and macOS Accelerate on an Apple M5.
Python was 3.13.11. Installed memory was 32 GiB.

The serial and parallel fixture runs passed.
Each payload contained 1,212,928 bytes.
The runner recorded eleven total command invocations, including compiler identification.
The retained output remained below 64 MiB.

The runner checks a 180-second build/run budget.
Source preflight, cleanup, and receipt writing have the limits documented in the qualification plan.
The runner does not guarantee an operating-system-enforced whole-process deadline.
The runner polls disk use and reserves receipt space.

This stop threshold is not a filesystem quota.
Memory was measured, not used as a termination gate.
See [the retained result](portable-kernel/sample-output-final/RESULT.json).

The regression tests check source corruption, payload mismatch, command failure, timeout cleanup, and old output protection.
No production runtime, frozen input, physics criterion, or material checkpoint was changed.
This is a small qualification result, not a general proof that the full solver is reliable.

Writing note: this report uses Simplified Technical English principles.
It has not received a complete ASD-STE100 dictionary or independent language certification.
