"""Short deterministic fault injection: cancellation must not corrupt fields."""
from contextlib import nullcontext
from pathlib import Path
import sys

import h5py
import numpy as np
import pytest
import tdgl
from tdgl.solver.runner import Runner
from flux_pinning.physics import Config, make_device, scales, epsilon_function

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/paper-reproduction'))
from compact_cycle_v2 import compact_recording


@pytest.mark.parametrize('step', [500,507])
@pytest.mark.parametrize('error', [KeyboardInterrupt,TimeoutError])
def test_real_runner_cancellation_matches_ordinary(tmp_path, monkeypatch, step, error):
    c = Config(mesh_edge_xi=.5, skip_time=0, solve_time=144, dt_max=.01)
    device = make_device(c)
    units = scales(c,device)
    original_init = Runner.__init__

    def injected_init(self,*args,**kwargs):
        original_init(self,*args,**kwargs)
        original_step = self.function
        def update(state,*a,**kw):
            if state['step'] == step:
                raise error('deterministic cancellation')
            return original_step(state,*a,**kw)
        self.function = update
    monkeypatch.setattr(Runner,'__init__',injected_init)
    paths = []
    for compact in (False,True):
        path = tmp_path/('compact.h5' if compact else 'ordinary.h5')
        paths.append(path)
        context = compact_recording(device,c.solve_time) if compact else nullcontext()
        catching = pytest.raises(TimeoutError) if error is TimeoutError else nullcontext()
        with catching,context:
            solution = tdgl.solve(device,tdgl.SolverOptions(solve_time=144,skip_time=0,
                dt_init=1e-6,dt_max=.01,adaptive=True,include_screening=False,
                terminal_psi=0,current_units='uA',field_units='mT',save_every=500,
                pause_on_interrupt=False,output_file=str(path)),
                applied_vector_potential=units['B_mT'],
                terminal_currents={'source':.375*units['Idp_uA'],'drain':-.375*units['Idp_uA']},
                disorder_epsilon=epsilon_function(c),seed_solution=None)
            assert solution.dynamics.time[-1] < c.solve_time
    with h5py.File(paths[0]) as ordinary,h5py.File(paths[1]) as compact:
        assert list(ordinary['data']) == list(compact['data'])
        key = max(ordinary['data'],key=int)
        a,b = ordinary[f'data/{key}'],compact[f'data/{key}']
        assert b.attrs['full_fields'] and a.attrs['step'] == b.attrs['step']
        for name in ('psi','mu','supercurrent','normal_current','induced_vector_potential'):
            assert np.array_equal(a[name][:],b[name][:])
        for name in a.get('running_state',{}):
            assert np.array_equal(a[f'running_state/{name}'][:],b[f'running_state/{name}'][:])
