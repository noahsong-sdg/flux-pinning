# Private opt-in scalar cache patch

Freeze before testing. No new physical benchmark or Tc search is registered.
Preserve the original source and every saved result.

The scalar kernel rebuilds fixed temperature-dependent phonon arrays at each iteration.
Reuse those arrays locally within one solve. Preserve subtraction and dot-product order.
Add a public Boolean option `cache_scalar_phonons=false` through `arguments`.
The default stays on the original path. An explicit cache request is supported only
for imaginary-axis constant DOS, scalar Coulomb, and a uniform Matsubara grid.
Reject unsupported explicit requests before allocation. No automatic fallback.
The cache must not persist in the input or survive into another temperature solve.

Create a separate candidate tree from the pinned current source. Generate an applyable
patch. Do not edit the frozen original tree or the relocated source bundle.
Keep production changes below 700 lines. Do not publish or send anything.

Check exact patch application; public keyword defaults; unsupported requests;
small generated kernel cases at several temperatures and sizes; alias ownership;
full vectors through repeated gap updates; original versus patched native solves
with generated inputs and identical iteration rows; an early hot termination.
Use exact bits, not a new numerical tolerance. All failures remain failures.
These small generated tests do not extend physical validation or the Nb timing claim.

One native test batch: at most 180 seconds including cleanup reserve,
64 MiB output and 1 GiB free disk; memory advisory, no new memory kill rule.
Use the reviewed external supervisor from portable-nb-v1 and existing local Julia/depot.
Offline build checks may precede it. Review independently before any new full Nb run.
The released upstream test file is inspected but its full physical suite is outside this bound.
No separate host is inferred from a VM on this Mac. No remote machine is started.
