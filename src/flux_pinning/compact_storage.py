"""Serialize only valid scalar buffer slots; no change to TDGL evolution."""
from contextlib import contextmanager
import hashlib
from pathlib import Path
from unittest.mock import patch

import numpy as np


def valid_running_state(values):
    """Return copied valid samples; reject anything except zero suffix padding.

    The pinned reader masks dt>0. Requiring a positive prefix and an entirely
    zero suffix prevents invalid samples from being silently discarded.
    """
    arrays = {name: np.asarray(value) for name, value in values.items()}
    dt = arrays['dt']
    if dt.ndim == 2 and dt.shape[0] == 1:
        dt = dt[0]
    if dt.ndim != 1 or not np.isfinite(dt).all() or np.any(dt < 0):
        raise ValueError('Invalid timestep buffer')
    count = int(np.count_nonzero(dt > 0))
    if np.any(dt[:count] <= 0) or np.any(dt[count:] != 0):
        raise ValueError('Timesteps must be a positive prefix followed by zero padding')
    result = {}
    for name, array in arrays.items():
        if (array.ndim not in (1, 2) or array.shape[-1] != len(dt)
                or not np.isfinite(array).all() or np.any(array[..., count:] != 0)):
            raise ValueError(f'Invalid scalar buffer or nonzero padding: {name}')
        # One-channel buffers are vectors; retain the channel axis for probes,
        # even with zero or one valid sample (unlike unconditional squeeze).
        if array.ndim == 2 and array.shape[0] == 1:
            array = array[0]
        result[name] = array[..., :count].copy()
    return result


@contextmanager
def compact_recorder():
    """Scoped CPU-only pyTDGL0.9.0 writer adapter; restored on every exit."""
    import tdgl.solver.runner as runner
    import tdgl.solver.solver as solver

    # Bind this serialization hook to the inspected production implementation.
    expected = RUNNER_SHA256
    if hashlib.sha256(Path(runner.__file__).read_bytes()).hexdigest() != expected:
        raise ValueError('Unsupported DataHandler source')
    original = solver.DataHandler
    if original is not runner.DataHandler:
        raise ValueError('DataHandler already replaced; refusing to wrap an unknown writer')

    class CompactDataHandler(runner.DataHandler):
        def save_time_step(self, state, data, running_state):
            arrays = None if running_state is None else valid_running_state(running_state)
            super().save_time_step(state, data, None)
            if arrays is not None:
                group = self.time_step_group[str(self.save_number-1)].create_group('running_state')
                for name, array in arrays.items():
                    group[name] = array

    with patch.object(solver, 'DataHandler', CompactDataHandler):
        yield


RUNNER_SHA256 = 'f673ca7887bf771a513a85cc973347913d2f0178532b18c001b19c267e66552e'
