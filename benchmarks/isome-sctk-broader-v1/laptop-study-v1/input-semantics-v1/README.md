# Admit supported public spectra

This checker supports two declared source formats. It has no material-name whitelist.
It checks byte identity, ordered column headers, units, and numeric structure.
It does not calculate Tc or certify upstream physics.

Use Python 3.11 or later. Run from this directory:

```sh
python3 -m unittest discover -v
python3 evaluate.py
python3 admit.py TiN.json
```

The evaluation admits Al, SOC-Pb, Nb, V3Si, and TiN with their explicit conventions.
TiN comes from a separate producer and was not used in the previous scalar panel.
Its file and source article were inspected before this check. The evaluation is not blind.
Pb has one negative ordinate. Admission requires explicit clipping permission.
The checker reports that change. The original file remains unchanged.

The normalization declaration is required but not independently certified.
The source URL is declared metadata. A matching hash does not authenticate the publisher.
These limits appear in each accepted record.
Passing this check does not admit a material to the qualified Nb Tc runner.

## Header correction

The first draft searched for header words anywhere in the line.
A reordered header could therefore pass while the parser read the wrong columns.
In simple terms, the labels were present but attached to different data.

The checker now requires the supported ordered header prefix.
It reads only the first two columns, as specified in the original contract.
Tests reject swapped columns and ignore unused columns.
The first revision and its results remain in `revision-001`.
The intended admission rules did not change.

This narrow fix enforces known file layouts.
A general heuristic column detector would add untested guessing and broader support claims.

## Remaining evidence gaps

No same-agent official-tool comparison was run.
No experimental Tc labels were evaluated.
No independent rederivation of DFPT input normalization was performed.
This study answers a limited input-format question, not the full user-benefit question.
