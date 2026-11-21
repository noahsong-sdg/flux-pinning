# Useful superconductivity calculations on a laptop

Technical report and article draft. 21 November 2026. Not published.

## The objective

Help a researcher answer this question:

**When is a low-cost isotropic calculation sufficient for a decision?**

The second question is equally important:

**When does omitted interaction information change that decision?**

The first users would be students, researchers, and engineers with public interaction data.
They would not need a computing cluster for every change to a superconductivity model.
This is a narrower objective than material discovery from a chemical formula.

## What calculation should we make faster?

Optimize the time needed for a verified transition temperature, T_c.
Keep the physical inputs, numerical resolution, and acceptance criteria fixed.
Report memory, preparation time, and unsuccessful work with the result.

Use the full temperature search as the main performance test.
Use one full gap-operator action as the smaller development test.
The operator takes a proposed gap shape and calculates its response.
Our iterative solver calls this operation many times.
A faster action is useful only if the complete search also becomes cheaper.

Do not use peak floating-point operations as the main target.
Do not use a small synthetic test to claim a production speed improvement.
Do not compare a cold reference with a warm candidate without charging preparation costs.

The accounting equation is:

    total time = input preparation + Z preparation + all operator actions
                 + solver updates + verification + temperature search

Z is the normal-state renormalization term.
It describes interaction corrections to electron propagation.
Its precise definition depends on the theory and code.

Report two costs when public prepared inputs are available.
One cost starts from those inputs.
The other includes their upstream generation, if that cost is known.
An unknown upstream cost must remain unknown.

## Why this part of the workflow?

Normal-state density functional theory, or DFT, calculates electronic structure.
Density functional perturbation theory, or DFPT, can calculate phonons and electron–phonon coupling.
We consume released outputs from these expensive upstream stages.
We are not currently reproducing those stages.

The downstream superconductivity calculation can reuse these inputs across temperatures and interaction choices.
That reuse makes it a useful laptop target.
It also limits the result to the supplied material structure and interaction model.
It cannot predict arbitrary materials without suitable upstream data.

IsoME solves isotropic Migdal–Eliashberg equations.
The isotropic approximation averages information about electronic momentum.
Its input can include the electron–phonon spectrum, density of states, and a screened Coulomb interaction.
The package already uses sparse frequency sampling.
A new wrapper alone is not a new numerical method.
[Source: IsoME paper](https://arxiv.org/html/2503.03559v2).

Our SCTK-based calculation retains more resolved interaction information.
We adapted its gap operator for bounded memory use.
We use tiles, streamed coefficients, exact reuse, and small blocks of trial vectors.
These techniques avoid storing the complete dense operator.
They do not eliminate the cost of repeated operator actions.

## What the literature already solves

| Work | Relevant result | Consequence for our project |
|---|---|---|
| Wang et al., PRB 102, 134503 (2020) | An intermediate representation compresses the frequency dependence of a linearized gap calculation. | Frequency compression is established work. We must compare with it. |
| Wallerberger et al., SoftwareX 21, 101266 (2023) | The sparse-ir libraries provide compact representations and sparse sampling. | Use an existing library before developing another representation. |
| Mori et al., PRB 110, 064505 (2024) | Compact frequency sampling supports anisotropic calculations for Al, Pb, and Nb, including temperatures below 1 K. | “Low-temperature laptop physics” needs a concrete cost comparison. Low-temperature capability alone is not novel. |
| IsoME, CPC 315, 109720 (2025) | Public isotropic workflows support several input and approximation levels. | Keep IsoME as a useful reference and possible user interface. |
| EPW theory documentation | Its superconductivity implementation describes intermediate representations and sparse sampling. | Compare against mature software, not only our original dense implementation. |

Sources: [Wang](https://arxiv.org/html/2004.08591),
[sparse-ir source release](https://github.com/ElsevierSoftwareX/SOFTX-D-22-00160),
[Mori](https://doi.org/10.1103/PhysRevB.110.064505),
[IsoME](https://arxiv.org/html/2503.03559v2),
[EPW](https://docs.epw-code.org/Theory.html#intermediate-representation-and-sparse-sampling).

Wang et al. compare roughly 150 representation coefficients with thousands of uniform frequency points in a Nb example.
These counts are not a measured speed ratio for our calculation.
The SCTK Coulomb quadrature is also not the gap-frequency grid in Eliashberg theory.
We cannot apply the reported reduction directly to SCTK's nmf parameter.

IsoME version 2 now includes a real-frequency solver.
That solver can address spectra without a separate analytic continuation step.
It is a different target from our pinned imaginary-frequency transition benchmark.
Do not upgrade the frozen study silently.
[Source: author release announcement](https://cheil.github.io/blog/2026/new-release-isome-v2/).

## The most useful development order

1. Release a small reproducibility package with clear input and model labels.
2. Profile a complete accepted temperature point.
3. Separate operator cost from the number of required actions.
4. Test exact operator optimizations against the saved physical action.
5. Test a better iterative method against the unchanged full residual and mode checks.
6. Measure the complete transition search, including failed attempts and controls.

Keep exact optimizations separate from approximations.
Changing cache storage can preserve every pair calculation.
Truncating a physical basis introduces a new numerical approximation.
The second change needs an error study.

Our long Al continuation shows why action count matters.
A candidate can appear stable inside a small basis while its full residual remains too large.
Faster pair arithmetic alone may not solve that problem.
Preconditioning and better subspace selection are candidates for later tests.
They are not implemented or validated improvements in this report.

## A concrete product and a research test

The useful product is a small command-line workflow.
It accepts a named public input set and explicit interaction choices.
It returns a T_c interval, verification status, runtime, and memory measurements.
It reports an unresolved result when the limits expire.
It does not convert failure into a physical prediction.

The useful research test compares this workflow against existing methods at equal numerical accuracy.
The primary result would be a cost-versus-error curve.
A secondary result would identify which interaction choices change a predeclared decision.
The study must include cases where the cheaper method is sufficient.

A possible decision is whether a calculation supports T_c above an operating threshold.
Choose that threshold before inspecting the ablation results.
Use interval bounds to classify supported, excluded, or unresolved cases.
This is a proposed test, not a completed engineering recommendation.
T_c alone does not establish useful current, field tolerance, manufacturability, or cost.

## What was completed now?

The [portable kernel package](portable-kernel/README.md) builds without the retained VM or private BLAS archive.
It uses the operating system's BLAS library.
It contains real pair and operator code with synthetic interaction coefficients.

The relocated macOS test produced identical payloads in all four runs.
The complete build and test sequence took 2.79 seconds.
Maximum individual child memory was 71,499,776 bytes, about 68.2 MiB.
This measurement includes compilation.
It is not the maximum combined memory of all processes.

The package is a qualification tool, not a complete material solver.
Linux is an intended build target but was not tested in this run.
A separate laptop test remains necessary before claiming general portability.

## Continue or stop?

Continue with the small software package and focused Nb attribution.
Pause the expansion of the six-material native campaign.
Preserve its registration, results, and unfinished checkpoints.

Stop a proposed extension if it only repeats an established interaction effect.
Continue if it supplies a verified cost reduction, a reusable numerical test, or a decision-relevant model comparison.
The independent [readiness report](INDEPENDENT_READINESS.md) records the remaining Nb work and its finite budget.

Writing note: this draft uses short sentences and defined technical terms.
Full ASD-STE100 vocabulary compliance has not been certified.
