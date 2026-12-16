from dataclasses import replace
import pytest
from test_actual_retained_compound import fixture
from c6_provision_replay import PinnedEntrance
from independent_world_context import read_independent_context
from mastra.families import Held
from rawlsing_next.pre553_c6_seam_contextual_entrances import HELD_WORLD_STATE
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
from rawlsing_next.tests.test_pre553_empirical_query import _build_source


def test_independent_world_and_retained_source(tmp_path,monkeypatch):
    e=fixture(tmp_path,'ALIGNED')
    out=e.read()
    entries=tuple(PinnedEntrance(p,p.ref,0) for p,_ in out.recipient.alternatives[0].provision.entrances)
    # Independent synthetic catalog source, never used as a C6 warrant.
    rows=[{'id':'W1','responses':{'Y':'1'}},{'id':'W2','responses':{'Y':'0'}}]
    src=_build_source('D19-INDEPENDENT-WORLD',rows)
    catalog=SelectedWorldCatalog({'source':src,'rows_hash':semantic_hash(rows),'publication':'2026-03-01'},structural_revision=True,sanction_revision=True)
    earlier=catalog.select(valid_at='2026-09-01',published_asof='2026-09-01')
    later=catalog.select(valid_at='2027-09-01',published_asof='2027-09-01')
    old_pin,new_pin=earlier.snapshot_hash,later.snapshot_hash
    original=catalog.read; reads=[]
    def read(snapshot,key):
        reads.append(key);assert key!='empirical';return original(snapshot,key)
    monkeypatch.setattr(catalog,'read',read)
    def run(snapshot,pin):
        start=len(reads)
        r=read_independent_context(e.s,e.finding,entries,catalog=catalog,snapshot=snapshot,expected_snapshot_hash=pin)
        assert len(reads)-start==5
        assert r['receipt_hash']==semantic_hash(r['material'])
        m=r['material'];assert m['crosswalk'] is None and m['combined_route_eligibility'] is None and m['route_probability'] is None
        assert m['world_or_actor_issuer'] is None and not m['operative_N10W']
        assert len(m['empirical_proposals'])==2
        assert all(p['world_prefix']['state']==HELD_WORLD_STATE and p['world_prefix']['cells']==[] for p in m['empirical_proposals'])
        return m
    a,b=run(earlier,old_pin),run(later,new_pin)
    assert a['empirical_proposals']==b['empirical_proposals']
    assert [r['state'] for r in a['structural']['routes'].values()]!=[r['state'] for r in b['structural']['routes'].values()]
    assert a['structural']['routes']['training']['state']=='ELIGIBLE'
    assert b['structural']['routes']['training']['state']=='BLOCKED_BY_MODELED_RULE'
    assert b['structural']['routes']['exit_constraint']['state']=='RESOURCE_CONSTRAINED'
    assert all(x['validation_ref'] for x in b['structural']['reads'].values())
    catalog.revoke('empirical') # unrelated catalog empirical permission must not license C6 or erase its independent hold.
    assert run(later,new_pin)==b
    catalog.revoke('training_fee')
    c=run(later,new_pin)
    assert c['structural']['routes']['training']['state']=='UNAVAILABLE_AUTHORITY_OR_CLOCK'
    assert c['empirical_proposals']==b['empirical_proposals']
    with pytest.raises(Held,match='pinned selected snapshot'):run(later,old_pin)
    # A changing permission frontier is not a coherent independent result.
    def change_during_read(snapshot,key):
        value=read(snapshot,key)
        if key=='exit_cost':catalog.revoke('civil_open')
        return value
    monkeypatch.setattr(catalog,'read',change_during_read)
    with pytest.raises(Held,match='authority or source acquisition changed'):
        run(later,new_pin)
    monkeypatch.setattr(catalog,'read',read)
    assert e.s.calls==1 and not e.e['path'].exists()
    resolver=e.s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    with pytest.raises((Held,WorkloadAdmissionError)):run(later,new_pin)
