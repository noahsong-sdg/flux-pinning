# Persistent worker comparison result

21 November 2026. Private local result.

## Accepted result

The persistent cached worker reduced recorded arm time from 105.91 to 47.98 seconds.
The ratio is 2.207 for this single paired observation.
The saved time is 57.92 seconds, or 54.69%.
Both arms reproduced the operational bracket 15.53125–15.625 K.
The physical inputs, convergence rules, and iteration counts remain unchanged.
The width describes the temperature-search resolution, not an experimental error bar.
This operational protocol does not provide a full-space eigenpair certificate.

| Measurement | Isolated cached arm | Persistent cached arm |
|---|---:|---:|
| Recorded runner or session time (s) | 105.9053 | 47.9812 |
| Outer arm time (s) | 105.9228 | 47.9814 |
| Child CPU time (s) | 109.4560 | 49.7884 |
| Peak sampled descendant RSS (GiB) | 1.653 | 1.608 |
| Valid memory samples | 391 | 177 |
| Memory sample errors | 0 | 0 |
| Julia process starts | 9 | 1 |

The independent [saved-result review](RESULT_REVIEW.md) passed.
See [the paired audit](result-001/AUDIT.json) and [raw study receipt](result-001/RESULT.json).

## What changed

The candidate keeps one Julia process available for the full search.
Each temperature still gets fresh parser arguments, material arrays, console state, and gap initialization.
Each solve constructs its own phonon cache.
The process collects unreachable objects after each point.
The measured time includes that collection.

The kernel-free fixture deliberately changed arguments, the mutable spectrum array, and console state.
The next request received fresh values.
The repeated 10 K requests had identical initial snapshots in the same process.
This test ran no gap map or nonlinear solver.
The fixture took 9.568 seconds and passed independent review.
See [the qualification review](QUALIFICATION_REVIEW.md).

The full material pair then checked the actual numerical calculation.
All nine classifications and iteration counts match.
All returned scalar Z and finite gap values have identical Float64 bits.
The hot cases use the same documented NaN threshold sentinel.
All printed iteration rows match.
The rounded rows are not a saved full-vector nonlinear trajectory.

## Point times

| Temperature (K) | Iterations on both paths | Isolated time (s) | Persistent time (s) |
|---:|---:|---:|---:|
| 4 | 49 | 11.5248 | 8.0324 |
| 16 | 746 | 7.2588 | 0.6526 |
| 10 | 66 | 6.9313 | 0.2912 |
| 13 | 124 | 7.0084 | 0.2988 |
| 14.5 | 268 | 7.2460 | 0.3563 |
| 15.25 | 809 | 7.6659 | 0.7787 |
| 15.625 | 3035 | 9.0795 | 2.4175 |
| 15.4375 | 1972 | 8.5478 | 1.6194 |
| 15.53125 | 44156 | 40.6004 | 33.4575 |

The persistent process became ready after 3.539 seconds.
That time is included in its first point and arm time.
Do not add startup to those times again.
Readiness precedes the first physical request and does not include all later compilation.

Short later solves show the largest proportional gains.
This pattern supports process and compilation reuse as the mechanism.
The experiment does not separately measure every compiler, library-load, and input-processing cost.
It does not accelerate nonlinear convergence: iteration counts are identical.

## Complete cost and hardware

The complete paired study took 154.078 seconds.
That total already includes preparation and the independent reader.
Preparation took 0.043 seconds. The reader took 0.114 seconds.
The separate reset fixture took 9.568 seconds.
Development and independent review time are not included in these solver measurements.

Both arms used the same existing installed Julia depot.
Dependency installation and downloads were excluded from both arms.
Both used Julia 1.10.10, one Julia thread, and one BLAS thread.
The host has an Apple M5 processor and 32 GiB of physical memory.
It was on AC power at admission and after the run.
Other user applications remained open.
See [the host record](HOST.json).

## Memory, storage, and limits

Peak sampled descendant RSS was 1.653 GiB for the baseline and 1.608 GiB for the candidate.
These observations do not establish a memory improvement.
Samples can miss short peaks and include monitoring children.
The individual-child high-water value is cumulative across both arms in the parent process.
Its final value was 1,787,461,632 bytes.
It is not a separate candidate process-tree peak.
Memory monitoring remained advisory.

The controller enforced the frozen point, arm, and shared output checks.
Both arms passed their limits and owned-process cleanup.
The study used 19,645,050 bytes before the final receipt and archive packaging.
The checked source archive adds 962,726 bytes.
Final retained files remained below the combined 64 MiB threshold.
Original package copies remain preserved on the host.
Git retains the archive instead of duplicate vendor trees.

Both the material and reset-fixture archives passed isolated temporary restoration checks.
Those checks used standard-library readers, checked experiment sources, archived inputs, and saved data.
They invoked no Julia or VM.
This is saved-evidence portability, not a clean-machine solver installation.

## Verification and scope

Forty-four focused Python tests passed.
The repository package build passed on the executed commit.
The typecheck retains one pre-existing missing metadata annotation in `environment.py`.
That file matches main in the checked source.
See [the exact source checks](FINAL_SOURCE_CHECKS.json) and [unit commands](FINAL_UNIT_CHECKS.json).
Generated upstream source retains its original whitespace for exact source auditing.

Execution used commit `78960d7`.
The frozen source-manifest hash was `83c78436c6be0e83a79c262ede92b9758057fa19a70b9a101ccbdaf5965cfb37`.
The original and persistent calculations used the same qualified cached scalar model.
This result is an additional process-reuse comparison, not a fresh original-versus-cached-kernel comparison.
Do not multiply ratios from separate experiments into a matched three-way performance claim.

This is one fixed-order pair on one host.
It does not establish performance variance, general laptop performance, or experimental Tc accuracy.
It does not establish resolved SCTK agreement, interaction attribution, or a novel numerical method.
The six-material native programme remains incomplete.

The next public-contribution gate is a clean installation and current-upstream audit.
The scalar reference now finishes within one minute on this host.
Further small runtime changes have less value until independent users can install and verify the package.
Input redistribution rights and second-host execution remain open release requirements.
