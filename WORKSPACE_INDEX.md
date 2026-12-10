# Flux-pinning research workspace

Current entry updated 2026-11-24. This is a navigation index, not a replacement for frozen
protocols, results or reviews. Read each study's current report before reusing
its numerical claims. No project code, scientific results or VM was changed
by the workspace tidy.

## Current entry

Read [the IsoME–SCTK technical brief](benchmarks/isome-sctk-broader-v1/TECHNICAL_BRIEF.md)
and [the native receipt-status guide](benchmarks/isome-sctk-broader-v1/code-fixes-v1/status-cli/README.md).
The broader native study is incomplete. The separate scalar
[fixed-Nb recipe](benchmarks/isome-sctk-broader-v1/laptop-study-v1/contribution-recipe-v1/release-candidate/README.md)
has a narrower verified scope. The records below retain the decisions made
on 9 November; they do not state the current scheduler or run status.

## Historical decision: 9 November 2026

The ultimate goal is now an IsoME benchmark against Kawamura et al., PRL 137,
196001 (2026), including an eventual assessment of superconducting length scales.
Start with the [new scope and asset gate](benchmarks/isome-sctk-v1/README.md).
This supersedes further isolation studies as the main objective; it does not
change any historical criteria or establish that the two methods have matched inputs.
Initial public metadata evidence was originally recorded under
`scratch/isome-sctk-asset-audit-v2/` (local untracked scratch export, retired in workspace cleanup).
The [release audit](benchmarks/isome-sctk-v1/RELEASE_AUDIT.md) now recovers the
exact SCTK revision and verifies the saved Nb Tc bracket and shared spectrum.
The [six-arm pilot is closed](benchmarks/isome-sctk-v1/continuation-v1/REPORT.md):
all six arms assessed; four operational brackets; overall frozen gate failed.
Low mu was unbracketed, stricter tolerance exhausted 100,000 iterations, and the
cutoff control shifted endpoints by +0.1875 K; the threshold control passed.
[Independent output review](benchmarks/isome-sctk-v1/continuation-v1/INDEPENDENT_REVIEW.md)
passed. There were 48 total physics calls including historical failures/recovery;
no further simulation or sweep is running. Original design and computational
amendments remain retained; acceptance tolerances were unchanged.
The qualified runner requires an awake, actively supervised batch;
actual Mac sleep/resume remains unvalidated. Original design snapshot lived under
`scratch/isome-sctk-preregistered-v1/` (local untracked scratch export, retired in workspace cleanup).

The user has stopped pursuing missing calibration data through author requests.
The next paper must have a reproducible central result from public inputs/code,
generated inputs, or measurements we can independently collect. The
[replacement decision](benchmarks/recent-papers-v1/REPLACEMENT_DECISION.md)
prioritizes IsoME, with a Josephson-junction alternative and Bodge as a teaching
fallback. The bounded IsoME niobium replay now reproduces the two authored
baseline brackets; independent saved-data audit passed. Its variable-DOS
cutoff/tolerance control failed the frozen bracket criterion. The separately
registered [six-arm isolation](benchmarks/isome-niobium-v1/isolation-v1/REPORT.md)
now attributes the resolved bin shift to the effective-Coulomb conversion choice
within the tested settings; independent audit passed. Physical prescription
remains unresolved; no extension has been run.

## Canonical studies

| Location | Start here | Scope/status |
| --- | --- | --- |
| `benchmarks/isome-niobium-v1/` | [Report](benchmarks/isome-niobium-v1/REPORT.md), [independent review](benchmarks/isome-niobium-v1/INDEPENDENT_REVIEW.md), [plot](benchmarks/isome-niobium-v1/comparison.svg) | Public pinned-source niobium baseline reproduction passed; one frozen consistency control failed. Six bounded arms, no extensions. |
| `benchmarks/recent-papers-v1/` | [STATUS.md](benchmarks/recent-papers-v1/STATUS.md), [normal-state report](benchmarks/recent-papers-v1/NORMAL_STATE_REPORT.md) | Five-paper partial reproductions and optical follow-ups. Same-film calibration remains unresolved; no further transient simulations authorized by the latest result. |
| `benchmarks/direct-iv-pair/` | [Reproduction report](benchmarks/direct-iv-pair/REPRODUCTION_REPORT.md), [technical note](benchmarks/direct-iv-pair/TECHNICAL_NOTE_DRAFT.md) | Closed partial TDGL reproduction; narrow evaluator-bug note is a draft, unpublished. No demonstrated PPO reproduction. |
| `artifacts/portable-reproduction-v1/` | [Independent review](artifacts/portable-reproduction-v1/independent-review/REVIEW.md) | Portable saved-data/bug demonstration; independent clean-volume verification. |
| `benchmarks/direction-experiments-v1/` | [README](benchmarks/direction-experiments-v1/README.md), [results](benchmarks/direction-experiments-v1/RESULTS.md) | Bounded high-field, homometric-array and twin-laminate direction tests. Read individual limitations. |
| `benchmarks/paper-reproduction/` | [README](benchmarks/paper-reproduction/README.md) | Historical frozen TDGL protocols, recorder forensics and released-layout audits; failed archives retained. |
| `benchmarks/analytical-transport/` | [Results](benchmarks/analytical-transport/RESULTS.md) | Manufactured static-potential/voltage checks; does not validate nonlinear TDGL or PPO. |
| `benchmarks/robinson/` | [README](benchmarks/robinson/README.md) | Retrospective sparse-measurement benchmark; do not reinterpret as a material-causal result. |
| `benchmarks/irradiation-raw-controls/` | [README](benchmarks/irradiation-raw-controls/README.md) | Historical irradiation/noise-validation work; inspect its closure before use. |

## Storage and preservation

- `benchmarks/` contains canonical scripts, pinned sources, protocols, saved
  outputs and reviews. Preserve these rather than treating them as caches.
- `scratch/` contains historical VM exports. Some contain unique source
  revisions and failed-run evidence: the directory name alone does not make
  an export disposable.
- `scratch/recent-papers-normal-final-v1/` is retained as a complete numerical
  export for the latest normal-state study; later interpretive Markdown can
  differ from that tested snapshot.
- `archives/retired-vms-20261107/` contains retained backups. No archives, active
  environments or VM volumes were removed in this tidy.
- [The exact duplicate manifest](CLEANUP_DUPLICATES_20261109.tsv) and
  [cleanup record](CLEANUP_20261109.md) identify the bounded cleanup. Older
  exports listed there require restoring the three shared input blobs from
  their retained byte-identical copies before a self-contained rerun.

All installation, downloaded code and project execution must use `safe-dev`.
Guest source is a copy: export valuable changes before an explicit sync.
