# Test the transition criterion

## Purpose

The earlier study reproduced a native small-gap stopping rule.
This study tests a different question: when does the normal state become linearly unstable?
It uses the same pinned scalar interaction model.
It does not replace or revise the earlier result.

Near a continuous transition, the gap is small.
The first-order change of the gap equation then forms a linear map.
Its largest algebraic eigenvalue reaches one at the candidate transition.
An eigenvalue with large negative magnitude is not this transition condition.

We transform the map to a symmetric matrix and use a standard eigenvalue solver.
The derivative is checked against the original native nonlinear map.
This is not a general proof of thermodynamic stability or experimental accuracy.

## Commands

Use Python 3.11 or later, Julia 1.10.10, and the installed pinned IsoME environment.
Run from this directory:

```sh
python3 -m unittest discover -v
python3 run.py qualify --julia /path/to/julia --depot /path/to/depot --output qualification-new
python3 read_results.py qualify qualification-new
```

After independent qualification review:

```sh
python3 run.py material --julia /path/to/julia --depot /path/to/depot --qualification qualification-new --output material-new
python3 read_results.py material material-new
```

Output directories must be new. The controller retains failed and partial results.
It has fixed deadlines, output limits, and a disk reserve.
Memory monitoring stays advisory. No dependencies are installed during a run.

## What the controls mean

The cutoff control changes the retained Matsubara range.
It also converts the Coulomb parameter consistently at each cutoff.
The quadrature control integrates a finer sampling of the existing spectral interpolant.
It adds no measured or first-principles information.

The bare-mu cases change an assumed physical interaction.
Their spread is a sensitivity result. It is not a statistical confidence interval.
These cases must remain separate from numerical convergence controls.

The reader reconstructs every bisection from saved point records.
It reports overlap with the earlier interval and numerical-control gates separately.
Completed execution does not imply that these scientific gates passed.
Only sampled monotonicity is checked. The native finite grid changes discretely with temperature.

Read `PLAN.md` for the frozen criteria and `PROGRAMME.md` for the later stages.
