from types import SimpleNamespace as N,ModuleType
from dataclasses import dataclass,replace
import sys
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from live_guard import live_sources

@dataclass(frozen=True)
class Snapshot:
    ref: str
@dataclass(frozen=True)
class Plan:
    access: object
    snapshot: object
    receipts: tuple
@dataclass(frozen=True)
class AccessPlan:
    access: object
@dataclass(frozen=True)
class Local:
    inquiry: object
@dataclass(frozen=True)
class Joined:
    inquiry: object
class Revoked(RuntimeError): pass

def capture(study):
    if study.revoked: raise Revoked('old or new resolver revoked')
    return study.snapshot

@pytest.fixture
def setup(monkeypatch):
    for name,fields in [('C35_TARGET_FAMILY',dict(capture=capture,Snapshot=Snapshot)),('C110_JOINT_REGENERATION',dict(Plan=Plan)),('C108_RECONSTRUCTION',dict(Plan=AccessPlan)),('C106_ROLE_ACCESS_RELATIONS',dict(Prepared=Local)),('C107_JOINED_ACCESS',dict(Prepared=Joined))]:
        mod=ModuleType(name);vars(mod).update(fields);monkeypatch.setitem(sys.modules,name,mod)
    a,b=Snapshot('old'),Snapshot('new');q=N(base=N(base=N(comparison=N(prepared=N(intent=N(snapshot=a))))))
    s=Local(q);access=AccessPlan(s);p=Plan(access,b,('receipt',));ad=(p,access,s,q,a,b,'receipt')
    return N(snapshot=a,calls=0,revoked=False),N(snapshot=b,calls=1,revoked=False),p,ad

def test_old_and_new_independently_revoked(setup):
    a,b,p,ad=setup
    live_sources(a,b,p,ad,(0,1))
    for study in (a,b):
        study.revoked=True
        with pytest.raises(Revoked):live_sources(a,b,p,ad,(0,1))
        study.revoked=False
    live_sources(a,b,p,ad,(0,1))

def test_changed_source_receipt_or_calls(setup):
    a,b,p,ad=setup
    for study in (a,b):
        old=study.snapshot;study.snapshot=Snapshot('different')
        with pytest.raises(DiscoveryHold):live_sources(a,b,p,ad,(0,1))
        study.snapshot=old
    for i in range(len(ad)):
        with pytest.raises(DiscoveryHold):live_sources(a,b,p,ad[:i]+ad[i+1:],(0,1))
    a.calls=1
    with pytest.raises(DiscoveryHold):live_sources(a,b,p,ad,(0,1))
