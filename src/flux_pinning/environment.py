"""Initial Gymnasium design environment; each step is one complete TDGL sweep.

The action toggles a metallic disk at one of 12 fixed sites. This intentionally
small action space makes the solver-to-environment connection inspectable.
It is not the paper's continuous add/remove/move action space.
"""
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable
import gymnasium as gym
import numpy as np
from .physics import Config
from .sweep import run, PROTOCOL


class FluxPinningEnv(gym.Env):
    metadata: dict[str, Any] = {'render_modes': []}

    def __init__(self, config: Config, output_root: Path, horizon: int = 4,
                 evaluator: Callable = run):
        if horizon < 1 or config.defects_xi:
            raise ValueError('Use a clean base configuration and a positive horizon.')
        self.config, self.output_root = config, Path(output_root)
        self.horizon, self.evaluator = horizon, evaluator
        self.sites = np.array([(x, y) for x in (-9., -3., 3., 9.) for y in (-4., 0., 4.)])
        self.radius = 1.0  # diameter 2 xi; separated disks, far from contacts/probes
        if config.length_xi <= 20 or config.width_xi <= 10:
            raise ValueError('The fixed action grid needs length > 20 xi and width > 10 xi.')
        self.action_space = gym.spaces.Discrete(len(self.sites))
        self.observation_space = gym.spaces.Dict({
            'occupied': gym.spaces.MultiBinary(len(self.sites)),
            'remaining': gym.spaces.Discrete(horizon + 1)})
        self.occupied = np.zeros(len(self.sites), dtype=np.int8)
        self.steps = 0
        self.ready = False
        self.evaluations = 0

    def observation(self):
        return {'occupied': self.occupied.copy(), 'remaining': self.horizon - self.steps}

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.occupied[:] = 0
        self.steps = 0
        self.ready = True
        return self.observation(), {'physics_evaluations': 0}

    def step(self, action):
        if not self.ready:
            raise RuntimeError('Call reset before stepping or after an episode ends/fails.')
        if not self.action_space.contains(action):
            raise ValueError('Action must index a candidate site.')
        proposed = self.occupied.copy()
        proposed[action] = 1 - proposed[action]
        defects = [[float(x), float(y), self.radius] for (x, y), used in zip(self.sites, proposed) if used]
        c = replace(self.config, defects_xi=defects)
        self.output_root.mkdir(parents=True, exist_ok=True)
        # Allocate names without overwriting results from earlier sessions.
        import tempfile
        folder = Path(tempfile.mkdtemp(prefix='evaluation-', dir=self.output_root)) / 'sweep'
        self.evaluations += 1
        self.ready = False  # exceptions must never become a plausible reward
        result = self.evaluator(c, folder)
        if result.get('status') != 'complete' or result.get('protocol') != PROTOCOL:
            raise RuntimeError('TDGL evaluation failed or used a stale normalization protocol.')
        bracket = result['thresholds'][str(c.threshold_V0)]
        if bracket['status'] != 'bracketed':
            raise RuntimeError('Critical current not bracketed; no reward assigned.')
        if not result.get('crossing_block_consistent'):
            raise RuntimeError('Time blocks disagree across the threshold; increase duration.')
        lo, hi = bracket['lower'], bracket['upper']
        if not np.isfinite([lo, hi]).all() or lo < 0 or hi <= lo:
            raise RuntimeError('Invalid critical-current bracket.')
        self.occupied = proposed
        self.steps += 1
        truncated = self.steps >= self.horizon
        self.ready = not truncated
        # Conservative reward; the full bracket remains in info for audit.
        return self.observation(), float(lo), False, truncated, {
            'critical_bracket_Jdp': bracket, 'output': str(folder),
            'physics_evaluations': len(c.currents_Jdp)}
