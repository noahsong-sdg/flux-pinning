"""Frozen compute-only schedule, combined storage and stale evidence boundaries."""
from pathlib import Path
import sys
import json
from types import SimpleNamespace
from contextlib import nullcontext

import h5py
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).parents[1]/'benchmarks/edge-bulk-continuation'))
import continuation as c


def test_only_missing_controls_in_fixed_order(monkeypatch):
    assert [n for b in c.BATCHES for n in b]==[4,5,6,7,8]
    assert c.STARTS==(0,1,3) and c.COUNTS==(1,3,5)
    assert c.ARMS==c.original.ARMS
    assert c.field_proxy is c.original.field_proxy
    monkeypatch.chdir('/work/project')  # retained historical seals use this documented fixture root
    c.preserved()  # actual stale interrupted ledger and archive are retained
    assert [r['index'] for r in c.original_rows()]==[0,1,2,3]


def test_combined_storage_cannot_ignore_old_bytes(tmp_path,monkeypatch):
    old,new=tmp_path/'old',tmp_path/'new'; old.mkdir(); new.mkdir()
    monkeypatch.setattr(c.original,'OUT',old)
    monkeypatch.setattr(c.storage,'FILE_BYTES',100)
    monkeypatch.setattr(c.storage,'TOTAL_BYTES',100)
    monkeypatch.setattr(c.storage,'ADMISSION_BYTES',70)
    (old/'failed').write_bytes(bytes(40)); (new/'point').write_bytes(bytes(30))
    c.admit(new)
    (new/'point').write_bytes(bytes(31))
    with pytest.raises(RuntimeError,match='reservation'): c.admit(new)
    (new/'point').write_bytes(bytes(61))
    with pytest.raises(RuntimeError,match='Combined storage'): c.check(new)


def test_mutated_original_failed_archive_is_rejected(tmp_path,monkeypatch):
    old=tmp_path/'old'; old.mkdir()
    failed=old/'active-04.h5'; failed.write_bytes(b'preserved failed bytes')
    physics=tmp_path/'freeze.json'; physics.write_text('frozen physics')
    receipt=tmp_path/'receipt.json'
    from audit_fixed_current import files
    c.write(receipt,dict(integrity_passed=True,run_complete=False,completed_points=4,files=files(old)))
    monkeypatch.setattr(c,'OLD_AUDIT',receipt)
    monkeypatch.setattr(c,'OLD_AUDIT_SHA',c.sha(receipt))
    monkeypatch.setattr(c.original,'OUT',old)
    monkeypatch.setattr(c.original,'REG',tmp_path)
    monkeypatch.setattr(c,'PHYSICS_SHA',c.sha(physics))
    monkeypatch.setattr(c.original,'preflight',lambda *_:None)
    monkeypatch.setattr(c.original,'preserved',lambda:None)
    c.preserved()
    failed.write_bytes(b'finite but changed failed bytes')
    with pytest.raises(ValueError,match='Original raw bytes'): c.preserved()


@pytest.mark.parametrize('batch,count',[(1,1),(2,3)])
def test_admission_rejects_incomplete_and_stale_receipts(tmp_path,batch,count):
    folder=tmp_path/f'batch-{batch-1}'; folder.mkdir()
    point=tmp_path/'point.json'; c.write(point,dict(value='original'))
    snapshot=folder/'writer-snapshot.json'; c.write(snapshot,dict(files=c.files(tmp_path)))
    receipt=tmp_path.parent/(tmp_path.name+'-receipt.json')
    data=dict(integrity_passed=True,run_complete=True,completed_new_points=count,
              completed_points=4+count,writer_sha256=c.sha(snapshot))
    c.write(receipt,data)
    c.admit_previous(tmp_path,batch,receipt,c.sha(receipt))
    c.write(receipt,data|dict(run_complete=False))
    with pytest.raises(ValueError,match='incomplete'):
        c.admit_previous(tmp_path,batch,receipt,c.sha(receipt))
    c.write(receipt,data)
    c.write(point,dict(value='modified'))
    with pytest.raises(ValueError,match='Stale previous'):
        c.admit_previous(tmp_path,batch,receipt,c.sha(receipt))


def test_final_worker_calls_frozen_decision_after_dynamics_serialization(tmp_path,monkeypatch):
    """Exercise the original module/local-name collision with a fake solver only."""
    import tdgl
    from tdgl.solution.data import DynamicsData
    from flux_pinning import compact_storage
    data=[]
    probes=[[0.,6.4],[0.,-6.4]]
    for n,arm in enumerate(c.ARMS):
        means={f'{a}:{b}':dict(clean=.04,bulk=.03,edge=.02)[arm[0]]
               for a,b in c.prior.fixed.WINDOWS}
        data.append(dict(zip(c.KEYS,arm))|dict(index=n,means=means,
            actual_probes_um=probes,field_proxy=c.field_proxy(means,probes),actual_dt_max=arm[3]))
    c.write(tmp_path/'ledger.json',dict(status='batch_complete',rows=data[4:8]))
    for n in range(4,8): c.write(tmp_path/f'point-{n:02d}.json',data[n])
    bundle=tmp_path/'mesh-025'; bundle.mkdir()
    dynamics=SimpleNamespace(dt=np.array([.0015]),time=np.array([.0015]),
        mu=np.zeros((2,1)),theta=np.zeros((2,1)))
    def publish(root,index):
        path=root/f'point-{index:02d}.h5'
        with h5py.File(path,'w') as f:
            f['epsilon']=np.ones(2)
            for name in ('psi','mu','supercurrent','normal_current','induced_vector_potential'):
                f[f'data/0/{name}']=np.ones(2)
        return path
    monkeypatch.setattr(c,'BATCHES',((4,),(5,6),(8,)))
    monkeypatch.setattr(c,'STARTS',(0,1,4))
    monkeypatch.setattr(c,'preflight',lambda *_:None)
    monkeypatch.setattr(c,'original_rows',lambda:json.loads(json.dumps(data[:4])))
    monkeypatch.setattr(c,'admit',lambda *_:None)
    monkeypatch.setattr(c,'check',lambda *_:None)
    monkeypatch.setattr(c,'verify_device',lambda *_:None)
    monkeypatch.setattr(c.resource,'setrlimit',lambda *_:None)
    monkeypatch.setattr(c.prior,'load_shared',lambda *_:SimpleNamespace(
        points=np.array(probes),probe_point_indices=np.array([0,1])))
    monkeypatch.setattr(c.storage,'publish',publish)
    monkeypatch.setattr(tdgl,'solve',lambda *_args,**_kwargs:SimpleNamespace(dynamics=dynamics))
    monkeypatch.setattr(compact_storage,'compact_recorder',nullcontext)
    monkeypatch.setattr(DynamicsData,'from_hdf5',lambda *_:dynamics)
    monkeypatch.setattr(c,'trace',lambda *_:(dynamics.dt,np.zeros(1)))
    monkeypatch.setattr(c.prior.fixed,'summarize',lambda *_:data[8]['means'])
    c.worker(tmp_path,2,'test-executable')
    result=json.loads((tmp_path/'decision.json').read_text())
    assert result==c.original.decision(data)
    assert json.loads((tmp_path/'ledger.json').read_text())['status']=='complete'
