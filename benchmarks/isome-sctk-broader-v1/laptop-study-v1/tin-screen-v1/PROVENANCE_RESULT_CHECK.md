# TiN result: provenance and physical-validity check

**Disposition: input identity and stated unit conversion supported; physical Tc validation unresolved.** This read-only check inspected the saved result, raw input, consuming source, author code and primary paper. No solver, normalization change, μ* adjustment or threshold change was performed.

## Verified input and unit path

The rehashed raw file is the author's [`TiN-prim-a2f-phdos.dat`](https://github.com/qnngroup/proj-KE-solver/blob/5b6bd747f80016da5ccd51db73c110a8ecc6abf6/TiN-prim-a2f-phdos.dat), commit `5b6bd747f80016da5ccd51db73c110a8ecc6abf6`, 49,049 bytes, SHA256 `291bcc13a45249c856a24d161c35ed0f1557e163d016b872ce958564c21eaebd`. Its header identifies THz, α²F and phonon DOS, in that order. `search.jl:tin_raw` consumes columns 1–2, checks this exact header/hash, multiplies frequency by `4.13566553853599` meV/THz, and leaves α²F unchanged. Saved `panel/INPUT.toml` records the same hash, conversion, amplitude scale 1 and 82.7133107707198-meV upper limit. The omitted first segment has zero α²F at both endpoints; it is not a missing finite spectral contribution under the declared linear interpolation.

The normalization λ = 2∫α²F(E)/E dE makes α²F invariant under the constant frequency-to-energy coordinate conversion: dE/E = dν/ν. No extra h, ℏ, spin or atom multiplier follows from that definition. Author [`solver.m`](https://github.com/qnngroup/proj-KE-solver/blob/5b6bd747f80016da5ccd51db73c110a8ecc6abf6/solver.m), lines 92–100, likewise uses hν, leaves α²F unchanged and applies an inverse conversion only to phonon DOS. **That code loads NbN, not TiN:** it corroborates the convention but does not establish a runnable TiN-to-Tc reproduction. No local column swap, angular-frequency conversion or amplitude rescaling was found in the inspected path.

## Material discrepancy must remain visible

The [primary paper](https://arxiv.org/html/2501.13791v3), Fig. 2(e), identifies TiN DFPT spectra; Appendix VII.4 describes bulk harmonic calculations. Table 1 gives TiN Tc ≈9 K, gap 1.4 meV and device thickness 200 nm. The text calls the parameters approximate and attributes the non-NbN superconducting properties to BCS self-consistency and DFPT. Appendix VII.3 explicitly distinguishes that approximation from full ME. These are not a measured TiN-film transition or a specified μ* ME benchmark.

The saved primary ME control envelope is 24.3958186–24.5056739 K, versus AD 24.9938152 K. Across the fixed μ*_AD = 0.08–0.15 cases the envelopes span 18.2317964–27.3250733 K. Thus every modeled case exceeds 10 K, whereas the paper's approximate 9-K parameter does not. The discrepancy is substantial and is **not resolved** by AD–ME agreement or by calling the input “bulk”: the paper also uses bulk DFPT. Different equations/Coulomb assumptions, upstream normalization or file-to-calculation correspondence remain possible explanations, not identified causes.

The available repository does not furnish an executable TiN parameter derivation binding this exact file to the table's 9 K. This audit does not reproduce the upstream DFPT generation or independently verify the file against the plotted curve. There is no positive evidence here of a mislabeled material, but author filename/header provenance is weaker than that missing end-to-end physical validation.

## Reporting consequence

Retain the fixed 4.2/10-K screens and all results unchanged. Eight AD/ME label agreements support a conditional computational comparison on this released input; ME added no demonstrated screen-decision benefit over AD here. They do not validate experimental TiN-film Tc, resolve the paper discrepancy, or demonstrate a useful device above 10 K. Do not fit μ* or rescale α²F to recover 9 K.

Evidence fingerprints: saved `result-001/AUDIT.json` SHA256 `7146820633e14fc119417f2a05aed8f45593a716789929e3561aeab595592266`; `panel/INPUT.toml` `193da825ad78efd53e3adcafea3c923a9c8eab515cd1c6903ca2d697fd389450`; retained author `solver.m` `ec46c0b82f091bbb21f8d0ebcfa36546f2d46672fcab0f9fe3195c266fe30b50`. Results were read, not rerun or independently re-solved.
