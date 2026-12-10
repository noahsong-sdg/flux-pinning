"""Known signal: unlike half cycles differ; like full cycles repeat."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'
sys.path.insert(0, str(ROOT))
from audit_mesh_diagnosis import aligned_errors


def test_alternating_half_cycles_require_same_parity_alignment():
    time = np.arange(1201.)
    values = np.column_stack((np.sin(2*np.pi*time/200), np.cos(2*np.pi*time/200)))
    events = np.arange(0., 1201., 100.)
    adjacent = aligned_errors({'field': values}, events)['field']
    assert min(adjacent) > 1.4
    for parity in (0, 1):
        full = aligned_errors({'field': values}, events[parity::2])['field']
        assert max(full) < 1e-12
