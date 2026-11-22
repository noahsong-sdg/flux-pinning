# Public spectral input admission

Register before execution. This study does not run a superconductivity solver.

Replace material whitelisting with two explicitly supported source formats:
QE scalar spectra headed Frequency[Ry], a2F, and the independent TiN format
headed E (THz), a^2F, PhDOS. Read the first two columns only.
Require a versioned manifest, source URL, file hash, units, normalization declaration,
and explicit negative-ordinate policy. Convert the energy axis only.
Reject disagreement between the declared format and the actual header.
Require finite, strictly increasing nonnegative frequencies and finite spectral values.
A zero-frequency row must have zero spectral value.
Reject negative values unless the manifest explicitly requests clipping.
Report any clipping. Do not certify the upstream normalization from declarations alone.

Evaluate Al, SOC-Pb, Nb, V3Si, and the new independent-producer TiN input.
The formats and source files have been inspected. This is not a blinded evaluation.
TiN is new to this solver programme, not an unseen-label accuracy test.
Require all five to pass with their explicit supported preprocessing choices.
Require the same Pb file without clipping permission to be refused.
Test wrong declared units, changed hashes, missing normalization, malformed rows,
nonfinite values, duplicate energies, and nonzero spectral value at zero energy.
Retain all outcomes. No fitted parameters, Tc labels, data requests, or network execution.

Limit the check to 60 seconds and 5 MiB of retained metadata.
Reuse existing raw payloads. Do not copy or modify them.
Input admission supports syntax, identity, units, and declared conventions.
It does not prove physical validity or extend the qualified Nb Tc CLI to arbitrary inputs.
