"""Actual B15/R16/R17 generated-source dependency court; no original rights."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from unittest.mock import patch
import pytest
from B15_SELECTED_CONCEPT_COURT import setup, session, CELLS, run as legacy_run
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_empirical_query as kernel
from rawlsing_next.pre553_empirical_objects import semantic_hash
from relational_context import develop_social_concept
from authored_world_handoff import formation_repertoire_offers


def test_baseline_revoke_advice_demonstrator(tmp_path):
    case=setup(tmp_path);left=case[3];original=d.read_country_s04_decision_inquiry_selected
    def revoked(*args,**kwargs):
        advice=original(*args,**kwargs)
        left.resolver.record=replace(left.resolver.record,currentness='REVOKED')
        return advice
    with patch.object(d,'read_country_s04_decision_inquiry_selected',side_effect=revoked):
        out,_,_=legacy_run(case,(CELLS[:1],CELLS),F(1,4))
    # Legacy callback supplied only free text, so its extrinsic source is
    # invisible to R16. This test remains an explicit limitation, not a claim
    # that a typed input can detect arbitrary hidden callback dependencies.
    assert len(out['records'])==3


def run(case, *, minimum=F(1,4), demand=(CELLS[:1],CELLS), revoke=None, tamper=False):
    e,menu,plan,left,lref,right,rref=case
    s=session(plan);auth,reg,root,child=_authority('B16-concept');qa,qr,qroot,qchild=_authority('B16-advice')
    advice=[]
    def interpret(view):
        return dict(concept=view['concept_context']['concept_before'],rival='domain-specific',question='What contrasts persist?',preferred_axis=next(iter(view['eligible_extension_axes']),None))
    def revise(view,proposal,motifs):
        return dict(interpretation='local contrast',remaining_question='Does it travel?',recipient_possibility='retain alternatives')
    def develop(view):
        k=view['inquiry'];assert view['evidence']['baseline_state']=='OBSERVED_FULL_CASE_SUPPORT'
        if k=='entitlement':return dict(concept='domain-conditioned',rival='general',disposition='REVISE',reason='local alternatives',measurement_question='Property?',next_inquiry='property')
        if k=='property':
            a=d.read_country_s04_decision_inquiry_selected(left,right,left_query_ref=lref,right_query_ref=rref,left_event_cell='1',right_event_cell='1',questions=(demand,),minimum_probabilities=(minimum,),discovery_authority=qa,authority_registry=qr,root_rule=qroot,child_rule=qchild,budget=1)
            if tamper:a=replace(a,inquiry_state='MARGINAL_EVIDENCE_SUFFICIENT')
            advice.append(a)
            need=a.inquiry_state=='FURTHER_AUTHORIZED_JOINT_REQUIRED'
            if revoke=='property':left.resolver.record=replace(left.resolver.record,currentness='REVOKED')
            return (dict(concept='provisional cross-domain',rival='independent domains',disposition='UNRESOLVED' if need else 'RETAIN',reason='threshold '+a.inquiry_state,measurement_question='Cross-domain?',next_inquiry='cross-domain' if need else None),(a,))
        if revoke=='cross-domain':left.resolver.record=replace(left.resolver.record,currentness='REVOKED')
        same=sum(x['raw_count'] for x in view['evidence']['baseline'] if x['output_states'][0]==x['output_states'][1])
        return dict(concept='aligned' if same==16 else 'contradictory',rival='opposite',disposition='RETAIN' if same==16 else 'FRACTURE',reason='observed joint',measurement_question='Material conditions?',next_inquiry=None)
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        with s:
            out=develop_social_concept(s,inquiries=menu,seed='entitlement',initial_concept='general',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=3,interpret=interpret,revise=revise,develop=develop)
    return out,s.stats(),advice


@pytest.mark.parametrize('mode,expected',[(False,'aligned'),('OPPOSED','contradictory')])
def test_typed_advice_seals_and_reaches_r17(tmp_path,mode,expected):
    case=setup(tmp_path,mode);out,stats,advice=run(case)
    assert out['concept']==expected and len(out['records'])==3
    dependency=advice[0].advisory_dependency()
    assert out['records'][1]['advisory_dependencies']==[dependency]
    assert out['checkpoint']['visits'][1]['outcome']['sealed_result_ref']['content_hash']==semantic_hash(out['records'][1])
    assert out['checkpoint']['visits'][2]['unit']['determinant_refs'][1]==out['checkpoint']['visits'][1]['outcome']['sealed_result_ref']
    with pytest.raises(ValueError):formation_repertoire_offers(out)
    offers=formation_repertoire_offers(out,advisory_dependencies=tuple(advice))
    assert offers['advisory_dependencies']==[dependency]
    assert all(s.get('advisory_dependency_refs')==[dependency['ref']] for s in offers['slices'] if s['inquiry'] in ('property','cross-domain'))
    assert all('advisory_dependency_refs' not in s for s in offers['slices'] if s['inquiry']=='entitlement')
    assert [x['blobs_read'] for x in stats['selected_sources']]==[16,13]
    # Revocation after R16 completes but before R17 formation preparation.
    left=case[3];left.resolver.record=replace(left.resolver.record,currentness='REVOKED')
    with pytest.raises(ValueError):formation_repertoire_offers(out,advisory_dependencies=tuple(advice))


@pytest.mark.parametrize('when',['property','cross-domain'])
def test_current_advisory_scope_checked_after_callbacks(tmp_path,when):
    with pytest.raises(ValueError,match='CURRENT|REVOKED|revok|current'):run(setup(tmp_path),revoke=when)


def test_sufficient_advice_is_still_a_dependency(tmp_path):
    case=setup(tmp_path);out,stats,advice=run(case,minimum=F(1,2),demand=(CELLS[:3],CELLS))
    assert len(out['records'])==2 and len(stats['selected_sources'])==1
    assert out['unexamined']==[{'id':'cross-domain','state':'UNKNOWN_NOT_SELECTED'}]
    good=formation_repertoire_offers(out,advisory_dependencies=tuple(advice))
    assert good['advisory_dependencies']==[advice[0].advisory_dependency()]
    # Missing, extra, duplicate, copied-but-altered, or unguarded receipt.
    for deps in ((),(advice[0],advice[0]),(replace(advice[0],inquiry_state='FURTHER_AUTHORIZED_JOINT_REQUIRED'),),(replace(advice[0],_dependency_guard=None),)):
        with pytest.raises(ValueError):formation_repertoire_offers(out,advisory_dependencies=deps)
    changed=deepcopy(out);changed['records'][1]['advisory_dependencies'][0]['material']['inquiry_state']='changed'
    with pytest.raises(ValueError):formation_repertoire_offers(changed,advisory_dependencies=tuple(advice))


def test_forged_advice_refused_in_r16(tmp_path):
    with pytest.raises(ValueError,match='ADVISORY_DEPENDENCY'):run(setup(tmp_path),tamper=True)


def test_actual_authored_formation_and_seal_reader(tmp_path):
    from authored_world_handoff import prepare_formation_authored_history,verify_handoff,repertoire_source_seals
    case=setup(tmp_path);out,_,advice=run(case);deps=tuple(advice)
    offers=formation_repertoire_offers(out,advisory_dependencies=deps)
    sl=next(s for s in offers['slices'] if s['inquiry']=='property' and len(s['offer_ids'])>=2)
    choice={'id':'relief','arena':'provision','carrier_roles':['worker','household'],'offer_ids':[sl['offer_ids'][0]],'public_notice_ids':['food_notice'],'interpretation':'fictional alternative','reproduction_channels':[{'resource':'food','provider_role':'collective','controller_role':'collective','beneficiary_role':'household','cost_bearer_role':'worker','renewal_condition':'reserve renewed','rule_id':'gate'}]}
    kwargs=dict(formation_choices=[choice],scenario_id='generated-formation',rationale='provisional research only',positions=[{'id':'position','actor':'worker','field':'relief_access','value':'admitted','effective_from':0,'effective_until':1}],rules=[{'id':'gate','operation':'EAT','location':'home','effective_from':0,'effective_until':1,'all_of':[{'kind':'RECORDED_POSITION','field':'relief_access','equals':'admitted'}]}],public_notices=[{'id':'food_notice','public':True,'location':'home','public_terms':['eat','available'],'public_text':'Food is available here.','effective_from':0,'effective_until':20}])
    packet=prepare_formation_authored_history(out,advisory_dependencies=deps,**kwargs)
    assert verify_handoff(packet,advisory_dependencies=deps)
    assert repertoire_source_seals(packet,advisory_dependencies=deps)[1][2]==packet
    assert packet['evidence']['formations'][0]['retained_slices'][0]['advisory_dependency_refs']==[advice[0].advisory_dependency()['ref']]
    assert len(packet['evidence']['formations'][0]['retained_alternatives'])>=2
    with pytest.raises(ValueError):verify_handoff(packet)
    case[5].resolver.record=replace(case[5].resolver.record,currentness='REVOKED')
    with pytest.raises(ValueError):repertoire_source_seals(packet,advisory_dependencies=deps)
