"""Actual independently selected M1–M5 world and cold retained C6 context.
The activity/clock/unit correspondence is explicitly TEST_ONLY modeled.
"""
from dataclasses import replace
import pytest
from mastra.families import Held
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
from rawlsing_next.tests.test_pre553_empirical_query import _build_source
from test_actual_retained_compound import fixture
from c6_provision_replay import PinnedEntrance
from independent_world_context import read_independent_context
from test_C56_WORLD_MATERIAL import world_case, bound_case
from C56_WORLD_MATERIAL import prepare_world_material


def test_actual_selected_values_condition_modeled_course_not_native_world(tmp_path):
    e=fixture(tmp_path,'ALIGNED'); out=e.read()
    entries=tuple(PinnedEntrance(p,p.ref,0) for p,_ in out.recipient.alternatives[0].provision.entrances)
    rows=[{'id':'W1','responses':{'Y':'1'}},{'id':'W2','responses':{'Y':'0'}}]
    src=_build_source('C56-INDEPENDENT-WORLD',rows)
    catalog=SelectedWorldCatalog({'source':src,'rows_hash':semantic_hash(rows),'publication':'2026-03-01'},
                                  structural_revision=True,sanction_revision=True)
    early=catalog.select(valid_at='2026-09-01',published_asof='2026-09-01')
    late=catalog.select(valid_at='2027-09-01',published_asof='2027-09-01')
    s,f,m,ad,c=world_case()
    outputs=[]; contexts=[]
    def read(snapshot,ctx):
        r=read_independent_context(e.s,e.finding,entries,catalog=catalog,snapshot=snapshot,
            expected_snapshot_hash=snapshot.snapshot_hash,course_context=ctx)
        assert r['receipt_hash']==semantic_hash(r['material'])
        return r['material']
    for snap in (early,late):
        q,mat,admitted,ctx=bound_case(s,f,m,ad,c,catalog,snap)
        assert mat.prepared.overlay.changes[0].extra_uses==(('tokens',2),)
        assert mat.prepared.overlay.changes[0].permits==(snap is early)
        outputs.append(read(snap,ctx)); contexts.append(ctx)
    a,b=outputs
    assert a['structural']['routes']['training']['state']=='ELIGIBLE'
    assert b['structural']['routes']['training']['state']=='BLOCKED_BY_MODELED_RULE'
    assert a['modeled_course_inquiry']['courses'][0]['signatures'][0]['historical_coverage']=='EVERY_PAST_SUPPORTS_CONTINUATION'
    assert b['modeled_course_inquiry']['courses'][0]['signatures'][0]['historical_coverage']=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert a['empirical_proposals']==b['empirical_proposals']
    for material,snap in zip(outputs,(early,late)):
        assert material['modeled_course_inquiry']['courses'][0]['material_basis']['snapshot_hash']==snap.snapshot_hash
        assert material['crosswalk'] is None and material['combined_route_eligibility'] is None
        assert material['route_probability'] is None and material['actor_state_transition'] is None
        assert not material['operative_N9'] and not material['operative_N10W']
    with pytest.raises(Held,match='contextual snapshot differ'):
        read(late,contexts[0])
    catalog.revoke('training_fee')
    with pytest.raises(Held,match='selected world material unavailable: training_fee'):
        read(early,contexts[0])
    assert e.s.calls==1 and not e.e['path'].exists()
