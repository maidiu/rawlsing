"""Same source, exact same cohort, two retained unary facts; logical sufficiency only."""
from fractions import Fraction as F
from dataclasses import replace
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from B10_SELECTED_ROUTING_COURT import source,basis,route
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_empirical_query as kernel
from rawlsing_next import pre553_s04_partially_identified_repertoire as p
from rawlsing_next.tests import test_pre553_s04_partially_identified_repertoire as pt
from B11_EVENT_CONSTRAINT_COURT import interval

CELLS=('A_AND_B','A_ONLY','B_ONLY','NEITHER')
QUESTIONS=((CELLS[:3],CELLS),(CELLS[:2],CELLS),(('A_AND_B',),CELLS),(('A_ONLY',),('A_ONLY','B_ONLY')))
MINIMA=(F(1,2),F(3,5),F(1,4),F(1,2))

def run(e,ac,aq,bc,bq,**kw):
    args=dict(left_query_ref=aq.ref,right_query_ref=bq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,minimum_probabilities=MINIMA)
    return d.read_country_s04_same_cohort_decisions_selected(source(e,ac),source(e,bc),**{**args,**kw})

@pytest.mark.parametrize('mode,joint_n',[(False,8),('OPPOSED',0)])
def test_same_marginals_different_actual_joint(tmp_path,mode,joint_n):
    e=acquire(tmp_path,mode);ac,aq,_=issue_followup(e,targets=('Y',));bc,bq,_=issue_followup(e,targets=('P',))
    demand=[((e['refs']['Y'],e['refs']['P']),{})]
    assert route(source(e),basis(e),demand).results[0]['answer'] is None
    # Independently acquired exact joint serves as hidden ground truth, not an input to the diagnostic.
    fresh,fq,_=issue_followup(e,targets=('Y','P'))
    m=fresh._read_s04_retained(fq.ref).first_consumer.knowledge.material()
    assert next(x['raw_count'] for x in m['complete_cells'] if x['cell']==['1','1'])==joint_n
    l,r=(x._read_s04_retained(q.ref).first_consumer.knowledge for x,q in ((ac,aq),(bc,bq)))
    reg,auth=pt._bridge(l,r,modified={'finite_population_n':16})
    e['path'].unlink()
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        got=run(e,ac,aq,bc,bq)
        assert route(source(e),basis(e),demand,additional_sources=(source(e,fresh),)).results[0]['answer'] is not None
        with pytest.raises(p.PartialIdentificationError,match='SAME_SOURCE_MUST_USE_ACTUAL_RESPONDENT_JOINT'):
            d.read_country_s04_bounded_events_selected(source(e,ac),source(e,bc),left_query_ref=aq.ref,right_query_ref=bq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,method='FINITE_FRAME',authority_registry=reg,common_frame_authority_ref=auth)
    assert got.cohort_comparison.material()['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
    assert [interval(a['interval']) for a in got.events[:3]]==[(F(1,2),F(1)),(F(1,2),F(1,2)),(F(0),F(1,2))]
    assert got.minimum_probabilities==MINIMA
    assert got.minimum_probability_decisions==('MINIMUM_MET_IN_ALL_ADMISSIBLE_COUPLINGS','MINIMUM_NOT_MET_IN_ANY_ADMISSIBLE_COUPLING','MINIMUM_UNRESOLVED__FURTHER_EVIDENCE_OR_PREMISE_REQUIRED','HELD_OR_POSSIBLY_UNDEFINED__FURTHER_PREMISE_REQUIRED')
    assert all('extremal_witnesses' not in a for a in got.events)
    assert [x['blobs_read'] for x in got.selected_sources]==[13,13]
    print(f'{mode}: exact joint overlap {joint_n}/16; same marginal decision bounds, no selected coupling or new I03')


def test_incompatible_scope_and_bad_demand(tmp_path):
    e=acquire(tmp_path);ac,aq,_=issue_followup(e,targets=('Y',));bc,bq,_=issue_followup(e,targets=('P',),risk='S');e['path'].unlink()
    with pytest.raises(ValueError,match='SAME_COHORT_QUERY_SCOPE_DECLARATIONS_DIFFER'):run(e,ac,aq,bc,bq)
    for bad in (None,(0,)*4,(F(0),)):
        with pytest.raises(ValueError,match='EXACT_MINIMUM'):run(e,ac,aq,bc,bq,minimum_probabilities=bad)
    with pytest.raises(ValueError):run(e,ac,aq,ac,aq)


def test_missing_response_and_mid_math_revocation(tmp_path):
    a_dir,b_dir=tmp_path/'a',tmp_path/'b';a_dir.mkdir();b_dir.mkdir()
    e=acquire(a_dir,'MISSING');ac,aq,_=issue_followup(e,targets=('Y',));bc,bq,_=issue_followup(e,targets=('P',));e['path'].unlink()
    with pytest.raises(ValueError,match='EXACT_SAME_OBSERVED_COHORT_REQUIRED'):run(e,ac,aq,bc,bq)
    e=acquire(b_dir);ac,aq,_=issue_followup(e,targets=('Y',));bc,bq,_=issue_followup(e,targets=('P',));e['path'].unlink()
    resolver=bc._resolver;old=resolver.record;original=p._event_constraint_answers
    def revoke(*a,**kw):
        result=original(*a,**kw);resolver.record=replace(old,currentness='REVOKED');return result
    with patch.object(p,'_event_constraint_answers',side_effect=revoke):
        with pytest.raises(ValueError):run(e,ac,aq,bc,bq)
    with pytest.raises(ValueError):run(e,ac,aq,bc,bq)
    resolver.record=old;assert run(e,ac,aq,bc,bq).events[0]['interval'] is not None


def test_equal_size_distinct_actual_memberships_refused(tmp_path):
    # Use native generated routing, not fabricated comparison receipts. P's
    # eligible members of risk S are the odd rows; Y's are the even rows.
    import B08_ECONOMY_FIXTURE as fixture
    original=fixture.RoutingEligibilityFact
    p_ref=fixture._ref('QUESTION_NATIVE','B05-P')
    s_ref=fixture._ref('RISK_SET','B08-ECONOMY-GENERATED-ALIGNED-S')
    def distinct(**kw):
        if kw['question_or_target_ref']==p_ref and kw['risk_set_ref']==s_ref:
            v='NOT_ELIGIBLE' if kw['typed_state']=='ELIGIBLE_APPLICABLE' else 'ELIGIBLE_APPLICABLE'
            kw.update(typed_state=v,applicability_state=v,routing_state=v)
        return original(**kw)
    with patch.object(fixture,'RoutingEligibilityFact',side_effect=distinct):
        e=acquire(tmp_path)
    ac,aq,_=issue_followup(e,targets=('Y',),risk='S');bc,bq,_=issue_followup(e,targets=('P',),risk='S')
    l,r=(x._read_s04_retained(q.ref).observation_scope for x,q in ((ac,aq),(bc,bq)))
    assert l.material()['i03_known_true_condition_n']==r.material()['i03_known_true_condition_n']==8
    assert l.material()['verified_eligible_member_set_sha256']!=r.material()['verified_eligible_member_set_sha256']
    assert d._retained_query_signature(aq)==d._retained_query_signature(bq)
    e['path'].unlink()
    with pytest.raises(ValueError,match='EXACT_SAME_OBSERVED_COHORT_REQUIRED'):run(e,ac,aq,bc,bq)
    print('actual 8/8 equal-size disjoint cohorts refused despite identical query scope declarations')
