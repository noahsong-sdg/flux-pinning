# Independent scalar transition study

Register before qualification and material calculations.

## Objective and scope

Test the normal-state linear instability of the pinned IsoME scalar Nb model.
This is a new study. Do not change or overwrite the earlier nonlinear acceptance criteria.
Keep the existing real-input results and all failed files.
The broader native six-material study stays paused.

## Equations

Use the uniform positive Matsubara grid and coupling from pinned native source.
With c=pi*kB*T, define Bminus[i,j]=lambda[abs(i-j)+1]-lambda[i+j].
Define A[i,j]=lambda[abs(i-j)+1]+lambda[i+j]-2*muME.
Then Z0[i]=1+c*sum(Bminus[i,:])/w[i].
The derivative of the native gap map at zero is J[i,j]=c*A[i,j]/(Z0[i]*w[j]).
The symmetric similar matrix is K[i,j]=c*A[i,j]/sqrt(Z0[i]*w[i]*Z0[j]*w[j]).
Use its largest algebraic eigenvalue, not the spectral radius.
Require finite entries and positive Z0. Check the eigenpair residual.
This tests a continuous instability in this model, not general thermodynamic phase stability.

## Qualification gates

Before a material search, test the analytic derivative against centered differences
of the unchanged native gap map. Use n=8,32; T=10,16 K; mu=0,0.3;
two signed deterministic directions; h/first-frequency=1e-2,1e-3,1e-4.
Require final relative derivative error below 1e-6 and smaller than at the largest h.
Check similarity and native zero-gap Z within 1e-12 relative error.
Require eigenpair residual below 1e-10.
Test a zero interaction and an analytic rank-one symmetric matrix.
Do not infer material accuracy from these manufactured cases.

## Frozen material cases

Fresh native parsing must reproduce the saved processed Nb spectrum hashes and muME.
Baseline: native 100-point processed spectrum; bare mu=0.3;
electronic scale 10000 meV; Matsubara cutoff 9000 meV.
Search 4–24 K with ten bisections. Require cold/hot endpoint eigenvalues above/below one.
Retain every temperature, grid size, eigenvalue, residual, and timing.
Reject a point with abs(eigenvalue-1)<1e-9 or residual above 1e-10.
Such a point is unresolved; never turn a numerical failure into a phase label.

Compare the baseline bracket with the saved nonlinear interval 15.4375–15.53125 K.
Require overlap for agreement at the previous search resolution.
Non-overlap is a discrepancy to diagnose, not permission to change the old criterion.

Run two lower-cutoff controls: 2250 and 4500 meV.
Convert bare mu consistently at each cutoff: muME=mu/(1+mu*log(10000/cutoff)).
Run 200- and 400-point linear resampling of the native processed spectrum at 9000 meV.
This tests quadrature of an existing interpolant, not new physical spectral information.
Run bare-mu sensitivity cases 0.2 and 0.4 at 9000 meV and native spectrum resolution.
These are assumed perturbations, not an experimental uncertainty distribution.
Keep numerical and physical sensitivities in separate tables.
For the highest two numerical levels, require midpoint changes <=0.09375 K;
otherwise record numerical qualification as incomplete. Do not extrapolate to infinite cutoff.

Record native Allen-Dynes values using the corresponding converted muAD, without fitting.
Compare 12,15.5,16 K decisions as interface demonstrations only.
No experimental accuracy or real screening utility follows from these thresholds.

## Resource and release limits

Qualification <=180 seconds. Material study <=900 seconds.
One Julia/BLAS thread; existing installed depot; no package installation during timing.
Use the existing owned-process cleanup and sleep-inclusive clock.
Retain at most 64 MiB output with a polled reserve; require 1 GiB free disk.
Memory monitoring remains advisory. Keep Obsidian and other user applications open.
No automatic retries, new nonlinear runs, external communication, or paid compute.
Independent review must clear qualification and code before the material study.
Panel expansion needs a separate input audit and bounded registration.
