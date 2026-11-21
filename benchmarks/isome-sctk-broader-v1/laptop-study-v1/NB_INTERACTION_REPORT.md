# Which interactions change the niobium prediction?

Technical report and article draft. 21 November 2026. Not published.

## The answer so far

The question is tractable within one fixed model.
The calculation is not yet complete.
The existing difference between IsoME and SCTK does not identify its physical cause.

Our completed SCTK A bracket is 8.05–8.1125 K.
Our specified scalar IsoME bracket is 15.53125–15.625 K.
Both values passed their registered checks.
The IsoME cases assume bare mu = 0.30 and an electronic scale of 10,000 meV.
The consistently converted 7,000 and 9,000 meV cutoff cases give the same bracket.
These scalar assumptions were not derived from the released SCTK interaction coefficients.
[Local evidence: completed Nb report](../../../native-macos-v1/continuation-v1/NB_COMPARISON_CLOSEOUT.md).

Subtracting interval bounds gives an IsoME-minus-SCTK difference of 7.41875–7.575 K.
This is an interval from numerical brackets.
It is not a statistical confidence interval or an experimental accuracy estimate.

## The physical terms in simple language

A phonon is a collective vibration of the crystal.
Electron–phonon coupling describes how electron states respond to these vibrations.
In a conventional superconductor, this interaction can support electron pairing.
It also changes normal electron propagation.
A consistent calculation retains both roles.

The spectral function alpha-squared-F combines phonon energies with averaged coupling information.
It is not just a phonon count.
The common coupling strength is an integral weighted by inverse phonon energy:

    lambda_ep = 2 integral [alpha_squared_F(omega) / omega] d omega

Units, normalization, and integration weights must match the chosen convention.
The symbol lambda_ep here is not the eigenvalue used to locate the transition.

Screened Coulomb interactions describe electron repulsion after the surrounding electrons respond.
Their frequency dependence can matter because electronic and phonon time scales differ.
A scalar mu-star is a reduced description at a specified cutoff.
It is not interchangeable with a bare mu at an electronic energy scale.
Changing a cutoff without the required conversion can change the effective model.

Spin fluctuations are time-dependent variations of the electron spin response.
Their effect depends on the pairing state and material.
For the conventional singlet states considered here, they can oppose phonon-supported pairing.
They also contribute to normal-state renormalization.
Do not infer the final T_c shift from one raw coefficient's sign.

## What earlier studies establish

| Study | Finding relevant to this question | What it does not establish for us |
|---|---|---|
| Tsutsumi et al., PRB 102, 214515 (2020) | A first-principles Nb/V study explicitly tested phonon, dynamical Coulomb, and spin-fluctuation contributions. | It does not supply our four missing matched endpoint calculations. |
| Davydov et al., PRB 102, 214508 (2020) | Coulomb pairing and normal-state mass corrections can substantially alter predictions. Results also depend on the phonon functional. | It does not prove that adding more interaction terms always improves agreement. |
| IsoME, CPC 315, 109720 (2025) | Coulomb-cutoff conversion is central to a consistent isotropic comparison. | A fitted scalar interaction is not a parameter-free reproduction of a resolved interaction. |
| Kawamura et al., PRL, DOI lrhl-j9bt | The framework treats finite-momentum pairs to calculate superconducting length scales. | Our zero-momentum T_c study does not reproduce the finite-momentum results. |

Sources: [Tsutsumi](https://arxiv.org/html/2010.06796),
[Davydov](https://arxiv.org/html/2007.12886),
[IsoME](https://arxiv.org/html/2503.03559v2),
[Kawamura](https://arxiv.org/html/2603.05123v2).

Tsutsumi et al. report Nb values of 7.0 K without plasmon or spin-fluctuation effects.
Their value becomes 9.9 K with the plasmon contribution, and 6.0 K with both contributions.
Those values use their own inputs and functionals.
They are literature results, not targets that our calculation must fit.
The important lesson is that the qualitative mechanism is already known.

Davydov et al. found that omitting Coulomb mass renormalization could produce large temperature overestimates.
They also found different results across Eliashberg and SCDFT approximations.
This supports testing complete interaction treatments rather than selecting only a pairing contribution.
It does not supply an attribution of our 7.5 K difference.

## The frozen four-arm test

Use the same Nb inputs, resolution, and transition extraction rule in every arm.
Keep phonon pairing and phonon renormalization in every arm.
Prepare each arm's own Z at each temperature.

| Arm | Spin fluctuations | Coulomb electronic Z | Pair coefficient | Electronic Z coefficient |
|---|---|---|---|---|
| A | On | On | C + S | S − C |
| B | Off | On | C | −C |
| C | On | Off | C + S | S |
| D | Off | Off | C | Omitted |

C and S name the released Coulomb and spin coefficient records.
These expressions describe the native coefficient transformation before integration.
Preserve the original arithmetic order in exact equivalence tests.
The coefficient sign is not the sign of the final temperature response.

Removing spin fluctuations gives B − A when Coulomb Z is present.
The same removal gives D − C when Coulomb Z is absent.
Removing Coulomb Z gives C − A with spin fluctuations present.
The same removal gives D − B with spin fluctuations absent.

The interaction contrast is:

    (D − C) − (B − A)

A nonzero result shows that the two changes are not additive within this model.
Use interval arithmetic for every contrast.
If X is [x_low, x_high] and Y is [y_low, y_high],
then X − Y is [x_low − y_high, x_high − y_low].
A contrast whose interval includes zero has an unresolved sign at that resolution.

## What is accepted and what remains missing?

A has a completed bracket and its registered controls.
D has an accepted 20 K hot point.
Its two starts give an eigenvalue of about 0.9074, below one.
D at 4 K is not accepted.

The last checked full residuals are about 4.6e-5 and 4.4e-5.
The fixed limit remains 1e-10.
B and C do not have completed native brackets.
Therefore none of the full factorial temperature contrasts can yet be reported.

The independent audit found 58 retired public input files that require exact restoration.
Their declared total size is 1,452,686,099 bytes.
The restored files require their original hash and runtime qualification checks.
The D4 scientific allowance has 29,670 seconds remaining after the full engineering reservation.

The engineering pool has 1,500 seconds remaining.
These allowances do not cover a guaranteed four-arm completion.
See the [independent readiness report](INDEPENDENT_READINESS.md).

The shortest credible continuation restores these inputs and resumes the saved D4 state.
It does not restart solved work.
Then it completes the D bracket and the missing B/C schedules with finite budgets.
No additional material solve ran during this report and package qualification.

## Limits of the attribution

This factorial can identify conditional sensitivities inside SCTK.
It cannot assign all of the between-code difference to spin fluctuations or Coulomb Z.
The two codes still use different momentum information, phonon treatments, and interaction representations.

A stronger bridge requires a qualified projection of the resolved interaction into scalar or energy-dependent inputs.
It must preserve state weights, spin factors, energy units, and normalization.
The first Chebyshev coefficient is not automatically the static screened interaction.
Fitting mu to the desired T_c would conceal the difference that we want to explain.

## What useful result could follow?

The useful result is a reproducible model-choice test with a measured computational cost.
For example, a cheap calculation may classify one threshold decision correctly despite a temperature bias.
Another decision may remain unresolved until a particular interaction is included.
This distinction can tell a researcher when additional input generation is worth its cost.

That decision test is a proposed extension.
It has not yet passed, and no novelty claim is established.
A useful negative result could show that projection uncertainty exceeds the interaction effect.
In that case, stop the physical attribution claim and publish only the supported software evidence, if useful.

Writing note: this draft follows Simplified Technical English principles.
Technical terminology is defined locally. Full dictionary compliance has not been certified.
