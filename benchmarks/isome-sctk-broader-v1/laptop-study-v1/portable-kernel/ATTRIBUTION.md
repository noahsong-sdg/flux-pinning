# Source attribution

Upstream SCTK: Mitsuaki Kawamura, copyright 2017.
Pinned source: https://github.com/mitsuaki1987/sctk/tree/47c06501da8ffd574c87469ddd6d5a2814171796

`weight.f90` extracts Kweight from `sctk_kernel_weight.f90` without changing its function body.
`block_linear_operator.f90` and `tiled_operator.f90` are local adaptations of the native gap-map calculation.
The cached-kernel modules and OpenMP changes are local project work.
The synthetic fixture and state modules are local qualification code.
All local adapters were saved before this packaging step.
The manifest records their exact retained origins and hashes.

The SCTK-derived sources are distributed under the GNU General Public License.
The retained distribution's license is included as `COPYING`.
This package preserves complete source for the included executable components.
The Python packaging and test code is provided under the same license terms for this bundle.
No affiliation with or endorsement by the upstream authors is implied.
