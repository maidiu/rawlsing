"""Actual generated country -> I03 -> S2F -> selected unary -> Q018/Q020.
No original issuer, joint across survey sources, or new acquisition in read path.
"""
from fractions import Fraction as F
from dataclasses import replace
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from B10_SELECTED_ROUTING_COURT import source,basis,route
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_s04_partially_identified_repertoire as p
from rawlsing_next import pre553_s04_uncertain_repertoire as u
from rawlsing_next import pre553_empirical_query as kernel
from rawlsing_next.tests import test_pre553_s04_partially_identified_repertoire as pt
from rawlsing_next.tests import test_pre553_s04_uncertain_repertoire as ut
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
CELLS=('A_AND_B','A_ONLY','B_ONLY','NEITHER')
QUESTIONS=((CELLS[:3],CELLS),(CELLS[:2],CELLS),(('A_ONLY',),('A_ONLY','B_ONLY')),(('NEITHER',),CELLS))

def rat(x): return F(x['numerator'],x['denominator'])
def bounds(a): return tuple(rat(a['interval'][k]) for k in ('lower','upper'))
@pytest.fixture
def estate(tmp_path):
    a_dir,b_dir=tmp_path/'a',tmp_path/'b';a_dir.mkdir();b_dir.mkdir()
    a,b=acquire(a_dir),acquire(b_dir,'OPPOSED')
    ac,aq,_=issue_followup(a,targets=('Y',));bc,bq,_=issue_followup(b,targets=('P',))
    l,r=(x._read_s04_retained(q.ref).first_consumer.knowledge for x,q in ((ac,aq),(bc,bq)))
    reg,auth=pt._bridge(l,r,modified={'finite_population_n':16})
    la=ut._auth(kind='UNCERTAINTY_METHOD',operation=u.INTERVAL_OPERATION,scope=ut._method_scope(l,ut._f(2,5),ut._f(3,5)),name='B12-left')
    ra=ut._auth(kind='UNCERTAINTY_METHOD',operation=u.INTERVAL_OPERATION,scope=ut._method_scope(r,ut._f(1,2),ut._f(7,10)),name='B12-right')
    bridge=ut._auth(kind='SOURCE_UNIVERSE_RELATION',operation=u.BRIDGE_OPERATION,scope=ut._bridge_scope(l,r,la.authority_ref,ra.authority_ref),name='B12-bridge')
    f=dict(authority_registry=reg,common_frame_authority_ref=auth)
    v=dict(authority_registry=AuthorityRegistry((la,ra,bridge)),left_interval_authority=la.authority_ref,right_interval_authority=ra.authority_ref,common_population_authority=bridge.authority_ref)
    a['path'].unlink();b['path'].unlink()
    return a,b,ac,bc,aq,bq,l,r,f,v

def run(e,method='FINITE_FRAME',**kw):
    a,b,ac,bc,aq,bq,l,r,f,v=e
    return d.read_country_s04_bounded_events_selected(source(a,ac),source(b,bc),left_query_ref=aq.ref,right_query_ref=bq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,method=method,**kw)

def test_actual_cold_exact_and_bounded_routes(estate):
    a,b,ac,bc,aq,bq,l,r,f,v=estate
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('unexpected new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('unexpected acquisition')):
        exact=route(source(a),basis(a),[((a['refs']['Y'],),{})]);assert exact.results[0]['route']=='EXACT_RETAINED_PROJECTION'
        absent=route(source(a),basis(a),[((a['refs']['Y'],a['refs']['P']),{})]);assert absent.results[0]['answer'] is None
        z=run(estate,**f,minimum_probabilities=(F(1,2),F(3,5),F(1,2),None))
    s=dict(left=l,right=r,left_event_cell='1',right_event_cell='1',**f)
    rel=p.identify_unobserved_overlap(**s)
    assert z.relation.ref==rel.ref and z.events==p.ask_partial_repertoire_events(relation=rel,questions=QUESTIONS,**s)
    assert bounds(z.events['answers'][0])==(F(1,2),F(1))
    assert bounds(z.events['answers'][1])==(F(1,2),F(1,2))
    assert z.minimum_probability_decisions==('MINIMUM_MET_IN_ALL_ADMISSIBLE_COUPLINGS','MINIMUM_NOT_MET_IN_ANY_ADMISSIBLE_COUPLING','HELD_OR_POSSIBLY_UNDEFINED__FURTHER_PREMISE_REQUIRED','NO_DECISION_DEMAND')
    assert all(len(x['selected_unit_hashes'])==1 for x in z.selected_sources)
    print('exact route remains separate; absent joint not zero; cold Q018 roots',[(x['blobs_read'],len(x['selected_unit_hashes'])) for x in z.selected_sources])

def test_q020_cold_exact_replay_and_decision(estate):
    a,b,ac,bc,aq,bq,l,r,f,v=estate
    z=run(estate,'ISSUED_POPULATION_INTERVALS',**v,minimum_probabilities=(F(4,5),F(3,10),None,None))
    s=dict(left=l,right=r,left_event_cell='1',right_event_cell='1',registry=v['authority_registry'],**{k:x for k,x in v.items() if k!='authority_registry'})
    rel=u.identify_uncertain_unobserved_overlap(**s)
    assert z.relation.ref==rel.ref and z.events==u.ask_uncertain_repertoire_events(relation=rel,questions=QUESTIONS,**s)
    assert rat(z.events['simultaneous_coverage_lower_bound'])==F(9,10)
    assert z.minimum_probability_decisions[:2]==('MINIMUM_UNRESOLVED__FURTHER_EVIDENCE_OR_PREMISE_REQUIRED','MINIMUM_MET_IN_ALL_ADMISSIBLE_COUPLINGS')
    print('cold Q020 conditional on issued intervals, coverage 9/10; no law selected')

def test_missing_wrong_and_mixed_bridge(estate):
    a,b,ac,bc,aq,bq,l,r,f,v=estate
    z=run(estate,minimum_probabilities=(F(0),None,None,None))
    assert all(x['interval'] is None for x in z.events['answers']) and z.minimum_probability_decisions[0].startswith('HELD')
    with pytest.raises(ValueError):run(estate,**f,left_interval_authority=v['left_interval_authority'])
    with pytest.raises(ValueError):run(estate,**f,minimum_probabilities=(0,None,None,None))
    badreg,badauth=pt._bridge(l,r,modified={'finite_population_n':15})
    z=run(estate,authority_registry=badreg,common_frame_authority_ref=badauth)
    assert all(x['interval'] is None for x in z.events['answers'])

def test_same_source_never_cross_source_fallback(estate):
    a,b,ac,bc,aq,bq,l,r,f,v=estate
    with pytest.raises(ValueError):d.read_country_s04_bounded_events_selected(source(a,ac),source(a,ac),left_query_ref=aq.ref,right_query_ref=aq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,method='FINITE_FRAME',**f)
    # Distinct archives but same source; use two separately retained unary queries.
    # Cannot substitute original multi-target unit as a unary premise.
    with pytest.raises(ValueError):d.read_country_s04_bounded_events_selected(source(a,ac),source(a),left_query_ref=aq.ref,right_query_ref=basis(a),left_event_cell='1',right_event_cell='1',questions=QUESTIONS,method='FINITE_FRAME',**f)

def test_revocation_after_math_does_not_release_result(estate):
    a,b,ac,bc,aq,bq,l,r,f,v=estate
    resolver=bc._resolver;old=resolver.record;original=p.ask_partial_repertoire_events
    def revoke(**kw):
        result=original(**kw);resolver.record=replace(old,currentness='REVOKED');return result
    with patch.object(p,'ask_partial_repertoire_events',side_effect=revoke):
        with pytest.raises(ValueError):run(estate,**f)
    with pytest.raises(ValueError):run(estate,**f)
    resolver.record=old;assert run(estate,**f).events['answers'][0]['interval'] is not None

def test_same_source_unary_archives_rejected_and_fresh_joint_reusable(tmp_path):
    a=acquire(tmp_path)
    ac,aq,_=issue_followup(a,targets=('Y',));bc,bq,_=issue_followup(a,targets=('P',))
    # Exact same-source answer genuinely absent before separately fixture-issued acquisition.
    demand=[((a['refs']['Y'],a['refs']['P']),{})]
    assert route(source(a),basis(a),demand).results[0]['answer'] is None
    l,r=(x._read_s04_retained(q.ref).first_consumer.knowledge for x,q in ((ac,aq),(bc,bq)))
    reg,auth=pt._bridge(l,r,modified={'finite_population_n':16})
    with pytest.raises(p.PartialIdentificationError,match='SAME_SOURCE_MUST_USE_ACTUAL_RESPONDENT_JOINT'):
        d.read_country_s04_bounded_events_selected(source(a,ac),source(a,bc),left_query_ref=aq.ref,right_query_ref=bq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,method='FINITE_FRAME',authority_registry=reg,common_frame_authority_ref=auth)
    fresh,fq,_=issue_followup(a,targets=('Y','P'));a['path'].unlink()
    with patch.object(d,'execute_issued_workload',side_effect=AssertionError('unexpected acquisition')):
        got=route(source(a),basis(a),demand,additional_sources=(source(a,fresh),))
    assert got.results[0]['route']=='EXACT_RETAINED_PROJECTION' and got.results[0]['selected_query_ref']==fq.ref
    print('same-source partial-ID substitution refused; newly fixture-issued actual joint becomes retained exact answer')
