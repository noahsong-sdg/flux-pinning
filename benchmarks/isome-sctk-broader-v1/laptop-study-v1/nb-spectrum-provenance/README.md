# Nb spectrum provenance

The retained original is the public PRL release's `nso/Nb1-151406/pwscf.a2F.dat`.
The release's public share identifier is `zqS4RXS8zaD26p5`.
The original Nb preregistration records this source and its hash.
The source study is [Kawamura et al.](https://doi.org/10.1103/lrhl-j9bt).
A redistribution-rights check remains necessary before public publication.
This local package is not a statement that every release asset has the code's license.

The original file contains 100 spectral rows.
Use its first column as frequency in Ry and its second column as alpha-squared-F.
The other columns are not the electronic DOS supplied to an Eliashberg calculation.

The converter multiplies frequency by the pinned IsoME constant 13605.662285137 meV/Ry.
It does not rescale alpha-squared-F.
It reproduces the current input byte for byte.
It rejects a changed source or an existing destination.

```sh
python3 convert.py converted-nb.dat
```

Expected output SHA-256:

    c85d1256c6ae96211d798afe4678d50cc0ff5126b72ddc3a1e6cee5c548ff3c3

The original spectral integral and resolved q-sum coupling differ by about 2 percent.
We retain that mismatch rather than normalizing the spectrum to the larger value.
The IsoME parser also interpolates the spectrum before integration.
Its reported coupling is therefore not identical to the original direct trapezoidal integral.
