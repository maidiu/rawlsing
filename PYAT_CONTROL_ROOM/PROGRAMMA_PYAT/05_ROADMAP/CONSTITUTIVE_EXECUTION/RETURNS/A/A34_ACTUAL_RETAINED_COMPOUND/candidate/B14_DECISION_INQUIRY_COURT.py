"""B13 decision sufficiency -> incumbent I05 scheduling -> selected actual B10 joint.
Only generated-source fixtures; no actor policy or native issuance.
"""
from fractions import Fraction as F
from dataclasses import replace
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from B10_SELECTED_ROUTING_COURT import source
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_empirical_query as kernel
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority,_ref

CELLS=('A_AND_B','A_ONLY','B_ONLY','NEITHER')
QUESTIONS=((CELLS[:3],CELLS),(CELLS[:2],CELLS),(('A_AND_B',),CELLS),(('A_ONLY',),('A_ONLY','B_ONLY')))
MINIMA=(F(1,2),F(3,5),F(1,4),F(1,2))

def setup(path,mode=False,with_joint=True,common=True):
    import B08_ECONOMY_FIXTURE as fixture
    e=acquire(path,mode)
    original=fixture._query
    def issued_common(*a,**kw):
        q=original(*a,**kw)
        return type(q)(typed_state=q.typed_state, authority_snapshot_refs=q.authority_snapshot_refs, dependency_refs=q.dependency_refs, producer_replay_locator_or_reference_root=q.producer_replay_locator_or_reference_root, **{**q.semantic_fields, 'requested_output_grain':{**q.requested_output_grain, 'risk_set_type':'COMMON_ELIGIBLE_RISK_SET'}}) if common else q
    # Explicit fixture issuance, before acquiring observations; no rewriting
    # retained query identity or weakening the incumbent B10 signature check.
    with patch.object(fixture,'_query',side_effect=issued_common):
        l,lq,_=issue_followup(e,targets=('Y',)); r,rq,_=issue_followup(e,targets=('P',))
    j,jq=(None,None)
    if with_joint:j,jq,_=issue_followup(e,targets=('Y','P'))
    e['path'].unlink()
    auth,registry,root,child=_authority('B14')
    args=dict(left_query_ref=lq.ref,right_query_ref=rq.ref,left_event_cell='1',right_event_cell='1',questions=QUESTIONS,minimum_probabilities=MINIMA,discovery_authority=auth,authority_registry=registry,root_rule=root,child_rule=child,budget=2)
    if with_joint:args.update(joint_source=source(e,j),joint_query_ref=jq.ref)
    return e,source(e,l),source(e,r),args,j

def run(x,**kw):
    e,l,r,args,j=x
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        return d.read_country_s04_decision_inquiry_selected(l,r,**{**args,**kw})

def test_sufficient_stops_before_opening_joint(tmp_path):
    x=setup(tmp_path)
    # Corrupt offer root. It must not gate the sufficient unary decision.
    bad=replace(x[3]['joint_source'],expected_root='0'*64)
    with patch.object(d,'_SelectedCountryQuestionReader',wraps=d._SelectedCountryQuestionReader) as readers:
        z=run(x,questions=QUESTIONS[:2],minimum_probabilities=MINIMA[:2],joint_source=bad)
    assert readers.call_count==2
    assert z.joint_offer_state=='OFFERED_NOT_SELECTED_FOR_THIS_DEMAND__EMPIRICAL_CONTENT_UNKNOWN'
    assert z.inquiry_state=='MARGINAL_EVIDENCE_SUFFICIENT' and z.observed_joint is None
    assert len(z.search.checkpoint.visits)==1 and not z.search.unvisited_unit_refs
    assert z.minimum_probability_decisions[:2]==('MINIMUM_MET_IN_ALL_ADMISSIBLE_COUPLINGS','MINIMUM_NOT_MET_IN_ANY_ADMISSIBLE_COUPLING')
    assert [r['blobs_read'] for r in z.selected_sources]==[13,13]
    assert not z.search.actor_v3_effect and not z.search.semantic_truth_effect and not z.search.global_negative_claim
    print('sufficient: one actual scheduler visit, two unary roots, no joint read')

@pytest.mark.parametrize('mode,intersection,state',[(False,F(1,2),'UNDEFINED_CONDITION__REVISE_DEMAND'),('OPPOSED',F(0),'OBSERVED_JOINT_DECISIONS_RESOLVED')])
def test_unresolved_schedules_joint_and_resolves_differently(tmp_path,mode,intersection,state):
    x=setup(tmp_path,mode)
    z=run(x)
    assert len(z.search.checkpoint.visits)==2 and z.observed_joint is not None
    assert z.search.checkpoint.visits[1].unit.parent_unit_ref==z.search.checkpoint.visits[0].unit.unit_ref
    assert z.search.checkpoint.visits[0].outcome.sealed_result_ref in z.search.checkpoint.visits[1].unit.determinant_refs
    assert z.inquiry_state==state and z.joint_offer_state=='SELECTED_ACTUAL_OBSERVED_JOINT'
    v=z.refined_events[2]['interval'];assert all(F(v[k]['numerator'],v[k]['denominator'])==intersection for k in ('lower','upper'))
    assert z.refined_events[2]['identification']=='EXACT_OBSERVED_JOINT_SAMPLE'
    assert z.minimum_probability_decisions[2].startswith('MINIMUM_MET' if intersection else 'MINIMUM_NOT_MET')
    assert [r['blobs_read'] for r in z.selected_sources]==[13,13,13]
    assert not z.search.actor_v3_effect and not z.search.semantic_truth_effect and not z.search.global_negative_claim
    print(f'{mode}: two actual scheduler visits; observed intersection {intersection}, {state}; selected roots 13+13+13')

def test_budget_and_missing_offer_preserve_unknown(tmp_path):
    x=setup(tmp_path)
    z=run(x,budget=1)
    assert z.inquiry_state=='FURTHER_AUTHORIZED_JOINT_REQUIRED' and z.observed_joint is None
    assert z.joint_offer_state=='OFFERED_SCHEDULED_UNKNOWN_UNVISITED'
    assert z.search.completeness_state=='PARTIAL_BUDGET_EXHAUSTED' and len(z.search.unvisited_unit_refs)==1
    no=run(x,joint_source=None,joint_query_ref=None)
    assert no.inquiry_state=='FURTHER_AUTHORIZED_JOINT_REQUIRED' and no.observed_joint is None
    assert no.joint_offer_state=='NO_EXPLICIT_JOINT_OFFER'
    assert not no.search.global_negative_claim and len(no.search.checkpoint.visits)==1
    # A certainly empty conditioner cannot be fixed by acquiring the joint.
    empty=run(x,questions=((CELLS[:1],()),),minimum_probabilities=(F(1,2),))
    assert empty.inquiry_state=='UNDEFINED_CONDITION__REVISE_DEMAND' and empty.observed_joint is None
    assert len(empty.search.checkpoint.visits)==1

def test_selected_wrong_query_and_revocation_refuse(tmp_path):
    x=setup(tmp_path)
    with pytest.raises(ValueError,match='EXACT_JOINT_MUST_MATCH_BOTH_UNARY_BASES'):
        run(x,joint_query_ref=x[3]['left_query_ref'])
    with pytest.raises(ValueError):run(x,child_rule=_ref('ADAPTIVE_PROPOSAL_RULE','foreign'))
    original=d._project_retained_questions
    def revoke(*a,**kw):
        result=original(*a,**kw)
        x[1].resolver.record=replace(x[1].resolver.record,currentness='REVOKED')
        return result
    with patch.object(d,'_project_retained_questions',side_effect=revoke):
        with pytest.raises(ValueError):run(x)


def test_different_declared_risk_grains_refuse(tmp_path):
    x=setup(tmp_path,common=False)
    with pytest.raises(ValueError,match='EXACT_JOINT_MUST_MATCH_BOTH_UNARY_BASES'):
        run(x)
    z=run(x,questions=QUESTIONS[:2],minimum_probabilities=MINIMA[:2])
    assert z.inquiry_state=='MARGINAL_EVIDENCE_SUFFICIENT' and z.observed_joint is None
