`scripts/verify_quickstart.py` incorporates the device construction and first
zero-field solve from Logan Bishop-Van Horn's pyTDGL quickstart (MIT license;
see THIRD_PARTY_LICENSE.txt). Retrieved 2026-10-19 from
https://github.com/loganbvh/py-tdgl/blob/aff2f3648dd965d3db95cf2d86ab3de2d10a1a1a/docs/notebooks/quickstart.ipynb

The scientific inputs are unchanged. Imports/output handling are standalone;
assertions, raw trace export and timing were added. Later notebook simulations
and animation/display cells are omitted. Solver installation is tdgl 0.9.0
from PyPI, not an unpinned Git checkout.
