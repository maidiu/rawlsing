"""B17: fresh selected-reader re-admission; generated authority only."""
import json
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from unittest.mock import patch
import pytest
import B16_ADVISORY_COURT as b16
from B08_ECONOMY_FIXTURE import Resolver
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_empirical_query as kernel
from rawlsing_next.pre553_empirical_objects import semantic_hash, ExactRef
from authored_world_handoff import formation_repertoire_offers


def fresh(source):
    return replace(source, resolver=Resolver(source.resolver.record))


def args(case, *, minimum=F(1,2), demand=(b16.CELLS[:3],b16.CELLS), budget=1, joint=False):
    _,_,plan,left,lref,right,rref=case
    a,r,root,child=b16._authority('B16-advice')
    kw=dict(left_query_ref=lref,right_query_ref=rref,left_event_cell='1',right_event_cell='1',
            questions=(demand,),minimum_probabilities=(minimum,),discovery_authority=a,
            authority_registry=r,root_rule=root,child_rule=child,budget=budget)
    if joint:kw.update(joint_source=fresh(plan[-1][1]),joint_query_ref=plan[-1][0])
    return fresh(left),fresh(right),kw


def cold(receipt,left,right,kw):
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        return d.readmit_country_s04_decision_advice_selected(receipt,left,right,**kw)


def test_persisted_r16_to_live_r17(tmp_path):
    case=b16.setup(tmp_path);out,_,advice=b16.run(case,minimum=F(1,2),demand=(b16.CELLS[:3],b16.CELLS))
    original=formation_repertoire_offers(out,advisory_dependencies=tuple(advice))
    persisted=tmp_path/'concept.json';persisted.write_text(json.dumps(out));del out,advice
    recovered=json.loads(persisted.read_text());receipt=recovered['records'][1]['advisory_dependencies'][0]
    left,right,kw=args(case)
    assert left.resolver is not case[3].resolver and right.resolver is not case[5].resolver
    assert not case[0]['path'].exists()
    with pytest.raises(ValueError):formation_repertoire_offers(recovered)
    actual=cold(receipt,left,right,kw)
    assert actual.advisory_dependency()==receipt
    assert formation_repertoire_offers(recovered,advisory_dependencies=(actual,))==original
    assert len(actual.search.checkpoint.visits)==1
    assert len(actual.selected_sources)==2
    print('cold CAS reads', [x['blobs_read'] for x in actual.selected_sources])
    left.resolver.record=replace(left.resolver.record,currentness='REVOKED')
    with pytest.raises(ValueError):formation_repertoire_offers(recovered,advisory_dependencies=(actual,))
    with pytest.raises(ValueError):cold(receipt,left,right,kw)


def test_exact_replay_and_not_receipt_authority(tmp_path):
    case=b16.setup(tmp_path);out,_,_=b16.run(case,minimum=F(1,2),demand=(b16.CELLS[:3],b16.CELLS))
    receipt=json.loads(json.dumps(out['records'][1]['advisory_dependencies'][0]))
    left,right,kw=args(case)
    bad=deepcopy(receipt);bad['material']['inquiry_state']='FORGED'
    with patch.object(d,'read_country_s04_decision_inquiry_selected',side_effect=AssertionError('invalid receipt opened source')):
        with pytest.raises(ValueError,match='RECEIPT_IDENTITY'):cold(bad,left,right,kw)
    digest=semantic_hash(bad['material']);bad['ref']=ExactRef('S04_SELECTED_DECISION_ADVICE','urn:rawlsing:s04:selected-decision-advice:'+digest,digest).as_dict()
    with pytest.raises(ValueError,match='REPLAY_MISMATCH'):cold(bad,left,right,kw)
    with pytest.raises(ValueError,match='REPLAY_MISMATCH'):cold(receipt,left,right,{**kw,'minimum_probabilities':(F(1,4),)})
    with pytest.raises(ValueError):cold(receipt,replace(left,expected_root='0'*64),right,kw)
    a,r,root,child=b16._authority('B17-foreign')
    with pytest.raises(ValueError,match='REPLAY_MISMATCH'):cold(receipt,left,right,{**kw,'discovery_authority':a,'authority_registry':r,'root_rule':root,'child_rule':child})


@pytest.mark.parametrize('mode,expected',[(False,'MINIMUM_MET'),('OPPOSED','MINIMUM_NOT_MET')])
def test_observed_joint_cold_and_unvisited_offer_stays_unopened(tmp_path,mode,expected):
    import B14_DECISION_INQUIRY_COURT as b14
    e,l,r,original_kw,_=b14.setup(tmp_path,mode)
    assert not e['path'].exists()
    def inputs(*,sufficient=False):
        a,reg,root,child=b16._authority('B14')
        kw={**original_kw,'discovery_authority':a,'authority_registry':reg,'root_rule':root,'child_rule':child,
            'joint_source':fresh(original_kw['joint_source']),
            'questions':(b14.QUESTIONS[0 if sufficient else 2],),
            'minimum_probabilities':(b14.MINIMA[0 if sufficient else 2],)}
        return fresh(l),fresh(r),kw
    left,right,kw=inputs()
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        first=d.read_country_s04_decision_inquiry_selected(left,right,**kw)
    assert first.observed_joint is not None and len(first.search.checkpoint.visits)==2
    receipt=json.loads(json.dumps(first.advisory_dependency())); del first
    left,right,kw=inputs()
    actual=cold(receipt,left,right,kw)
    assert actual.advisory_dependency()==receipt and actual.observed_joint is not None
    assert actual.inquiry_state=='OBSERVED_JOINT_DECISIONS_RESOLVED'
    print(mode,'joint decisions',actual.minimum_probability_decisions,'CAS reads',[x['blobs_read'] for x in actual.selected_sources])
    assert actual.minimum_probability_decisions[0].startswith(expected)
    assert [x['blobs_read'] for x in actual.selected_sources]==[13,13,13]
    kw['joint_source'].resolver.record=replace(kw['joint_source'].resolver.record,currentness='REVOKED')
    with pytest.raises(ValueError):actual.advisory_dependency()
    with pytest.raises(ValueError):cold(receipt,left,right,kw)
    # Sufficient marginal advice must not open even a revoked offered root.
    left,right,kw=inputs(sufficient=True)
    kw['joint_source'].resolver.record=replace(kw['joint_source'].resolver.record,currentness='REVOKED')
    first=d.read_country_s04_decision_inquiry_selected(left,right,**kw)
    assert first.observed_joint is None and len(first.selected_sources)==2
    actual=cold(json.loads(json.dumps(first.advisory_dependency())),left,right,kw)
    assert actual.joint_offer_state=='OFFERED_NOT_SELECTED_FOR_THIS_DEMAND__EMPIRICAL_CONTENT_UNKNOWN'
    assert [x['blobs_read'] for x in actual.selected_sources]==[13,13]
