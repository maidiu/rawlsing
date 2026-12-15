"""Actual D19 generated retained source and structural context; independent modeled course.
No common world/empirical crosswalk or actor issuance.
"""
from dataclasses import replace
import pytest
from test_actual_retained_compound import fixture
from c6_provision_replay import PinnedEntrance
from independent_world_context import read_independent_context
from mastra.families import Held
from rawlsing_next.pre553_empirical_objects import semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
from rawlsing_next.tests.test_pre553_empirical_query import _build_source
from C41_PRACTICE_CHANGE import (CourseContextScope, CourseContextInput,
    IndependentAnswer, ParticipantOffer)
from test_C51_HISTORICAL_COVERAGE import mixed


def test_retained_context_consumes_live_modeled_course_without_crosswalk(tmp_path,monkeypatch):
    e=fixture(tmp_path,'ALIGNED'); out=e.read()
    entries=tuple(PinnedEntrance(p,p.ref,0) for p,_ in out.recipient.alternatives[0].provision.entrances)
    rows=[{'id':'W1','responses':{'Y':'1'}},{'id':'W2','responses':{'Y':'0'}}]
    src=_build_source('C52-INDEPENDENT-WORLD',rows)
    catalog=SelectedWorldCatalog({'source':src,'rows_hash':semantic_hash(rows),'publication':'2026-03-01'},
                                 structural_revision=True,sanction_revision=True)
    snapshot=catalog.select(valid_at='2026-09-01',published_asof='2026-09-01')
    s,f,m,ad,c=mixed()
    scope=CourseContextScope('independent modeled course',m,(('local-course',c),))
    ctx=CourseContextInput(scope,s,f,(*ad,scope))
    def run(context=None):
        r=read_independent_context(e.s,e.finding,entries,catalog=catalog,snapshot=snapshot,
            expected_snapshot_hash=snapshot.snapshot_hash,course_context=context)
        assert r['receipt_hash']==semantic_hash(r['material'])
        return r['material']
    old=run(); initial=run(ctx)
    assert {k:v for k,v in initial.items() if k!='modeled_course_inquiry'}==old
    assert initial['modeled_course_inquiry']['courses'][0]['signatures'][0]['historical_coverage']=='SOME_PASTS_SUPPORT_CONTINUATION'
    probe=ParticipantOffer(1,'q',('R',),'independent modeled record capability')
    answer=IndependentAnswer(m.premise,probe,'ACTIVE_PROFILE',(0,),'test:q','independent modeled answer')
    revised=replace(scope,answers=(answer,))
    ctx2=replace(ctx,scope=revised,admitted=(*ad,probe,answer,revised))
    new=run(ctx2)
    assert new['modeled_course_inquiry']['courses'][0]['signatures'][0]['historical_coverage']=='EVERY_PAST_SUPPORTS_CONTINUATION'
    assert {k:v for k,v in new.items() if k!='modeled_course_inquiry'}==old
    catalog.revoke('training_fee')
    changed=run(ctx2)
    assert changed['structural']['routes']['training']['state']=='UNAVAILABLE_AUTHORITY_OR_CLOCK'
    assert changed['modeled_course_inquiry']==new['modeled_course_inquiry']
    assert changed['empirical_proposals']==new['empirical_proposals']
    for material in (initial,new,changed):
        assert material['crosswalk'] is None and material['combined_route_eligibility'] is None
        assert material['route_probability'] is None and material['actor_state_transition'] is None
        assert not material['operative_N9'] and not material['operative_N10W']
    # A structural authority change inside the modeled read must also hold.
    import C41_PRACTICE_CHANGE as comparison
    original=comparison.read_modeled_course_context
    def revoking(context):
        result=original(context)
        catalog.revoke('civil_open')
        return result
    monkeypatch.setattr(comparison,'read_modeled_course_context',revoking)
    with pytest.raises(Held,match='authority or source acquisition changed'):
        run(ctx2)
    monkeypatch.setattr(comparison,'read_modeled_course_context',original)
    s[0].observations=()
    with pytest.raises(Held,match='changed comparative evidence'):
        run(ctx2)
    assert e.s.calls==1 and not e.e['path'].exists()
