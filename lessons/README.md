# Learn superconductivity through the experiment

Open [01-kramer-scaling.ipynb](01-kramer-scaling.ipynb) in Cursor or Jupyter and
select `/Users/noahs/Developer/flux-pinning/.venv/bin/python` as the kernel
(or your checkout's `.venv/bin/python`). Saved outputs also render on GitHub.

The lesson follows **predict → run → explain**:

1. Extract a critical-current bracket from saved I–V data.
2. Distinguish a vortex's amplitude and phase from a material inclusion.
3. Derive the peak of a normalized pinning-force curve.
4. Derive a Kramer plot and test it on explicitly synthetic data.
5. Convert the existing single-field TDGL result to a force-density proxy and
   design a future fixed-layout field sweep.

No new TDGL solve runs in the notebook. Its cells take seconds; allow about
20–30 minutes for the questions. Analytical, schematic and simulated outputs
are labeled separately. The field sweep at the end is a proposal for review.

From the repository root, reproduce every output:

```sh
.venv/bin/python -m jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=60 lessons/01-kramer-scaling.ipynb
```

Or launch Jupyter yourself:

```sh
.venv/bin/python -m jupyter lab lessons/01-kramer-scaling.ipynb
```

The notebook's assertions check normalization, endpoints, peak position and the
synthetic Kramer intercept. `tests/test_kramer_lesson.py` executes its actual code
from both supported working directories, using the committed sample data.
