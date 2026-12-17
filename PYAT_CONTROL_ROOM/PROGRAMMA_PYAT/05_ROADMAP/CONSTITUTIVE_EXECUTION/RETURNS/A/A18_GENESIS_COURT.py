"""Actual composed retained research -> fictional ledger genesis -> material settlement.
No runtime actor-development, native or protected authority.
"""
from copy import deepcopy
from dataclasses import replace
import pytest
import B16_ADVISORY_COURT as b16
from authored_world_handoff import (formation_repertoire_offers,
    prepare_formation_authored_history, initialize_repertoire_world, verify_handoff)
from um_sorok_organism.types import blank_world, adult, Attempt
from um_sorok_organism.storage import ResearchLedger, Conflict, Missing
from um_sorok_organism.world import resolve


def packet(out, deps, access):
    offered=formation_repertoire_offers(out,advisory_dependencies=deps)
    sl=next(s for s in offered['slices'] if s['inquiry']=='cross-domain' and len(s['offer_ids'])>=2)
    choices=[{'id':'relief','arena':'provision','carrier_roles':['worker','household'],
        'offer_ids':[oid],'public_notice_ids':['food_notice'],'interpretation':'explicit fictional alternative',
        'reproduction_channels':[{'resource':'food','provider_role':'provision group','controller_role':'collective',
            'beneficiary_role':'household','cost_bearer_role':'worker','renewal_condition':'authored renewal','rule_id':'gate'}]}
        for oid in sl['offer_ids'][:1]]
    return prepare_formation_authored_history(out,advisory_dependencies=deps,formation_choices=choices,
        scenario_id='A18-fictional-relief',rationale='Independent empirical and material premises',
        positions=[{'id':'position','actor':'worker','field':'relief_access','value':access,'effective_from':0,'effective_until':1}],
        rules=[{'id':'gate','operation':'EAT','location':'home','effective_from':0,'effective_until':1,
                'all_of':[{'kind':'RECORDED_POSITION','field':'relief_access','equals':'admitted'}]}],
        public_notices=[{'id':'food_notice','public':True,'location':'home','public_terms':['eat','available'],
                         'public_text':'Food is available here.','effective_from':0,'effective_until':20}])


@pytest.fixture(scope='module')
def cases(tmp_path_factory):
    results=[]
    for mode in (False,'OPPOSED'):
        case=b16.setup(tmp_path_factory.mktemp('a18-research'),mode)
        out,stats,advice=b16.run(case)
        assert len(out['records'])==3 and stats['original_native_i03_queries_executed']==0
        results.append((case,out,tuple(advice)))
    return results


def test_factorial_genesis_and_actual_world_effect(tmp_path,cases):
    all_offers=[]; effects=[]
    for idx,(_,out,deps) in enumerate(cases):
        ps=[packet(out,deps,a) for a in ('admitted','excluded')]
        assert ps[0]['evidence']==ps[1]['evidence']
        all_offers.append(ps[0]['evidence']['repertoire_offers'])
        row=[]
        for access,p in zip(('admitted','excluded'),ps):
            w=blank_world();a=adult('worker','Mara');original=deepcopy((w,a,p))
            db=tmp_path/f'{idx}-{access}.sqlite'
            ledger=ResearchLedger(str(db))
            try:
                result=initialize_repertoire_world(ledger,w,[a],p,advisory_dependencies=deps)
                assert result['grade']=='FICTIONAL_RESEARCH_GENESIS_NOT_NATIVE_ADMISSION'
                assert (w,a,p)==original
                assert ledger.source(result['authored_history_ref'])['content']==p
                assert ledger.source('authored_structural_history')['content']==p['authored_structural_history']
                ledger.verify_chain()
            finally:ledger.close()
            # Actual persisted world state, separate from fresh research admission.
            ledger=ResearchLedger(str(db))
            try:
                v,state=ledger.world();people=ledger.actors()
                assert v==0 and people['worker']==a
                assert ledger.source(result['authored_history_ref'])['content']==p
                assert state['structural_history_origin']['native_structural_authority'] is False
                before=state['sites']['home']['food']
                resolution=resolve(state,people,Attempt('worker','EAT'))
                delta=state['sites']['home']['food']-before
                assert (resolution.status,delta)==(('PERFORMED',-1) if access=='admitted' else ('BLOCKED',0))
                assert state['material_gate_audit'][-1]['not_actor_self_knowledge'] is True
                assert state['clock']==1
                # Resolution is actual incumbent world execution on a recovered
                # detached state; no claim of full ConstitutiveRuntime step/commit.
                assert ledger.world()[1]['clock']==0
                row.append((resolution.status,delta))
            finally:ledger.close()
        effects.append(row)
    assert all_offers[0]!=all_offers[1]
    assert effects[0]==effects[1]==[('PERFORMED',-1),('BLOCKED',0)]
    print('actual empirical concept contrast:',cases[0][1]['concept'],cases[1][1]['concept'],'independent world effects',effects)


def test_failed_ingress_and_historical_seal_not_current_grant(tmp_path,cases):
    case,out,deps=cases[0];p=packet(out,deps,'admitted');w=blank_world();a=adult('worker','Mara');orig=deepcopy((w,a,p))
    led=ResearchLedger(str(tmp_path/'history.sqlite'))
    try:
        with pytest.raises(ValueError):initialize_repertoire_world(led,w,[a],p)
        with pytest.raises(Missing):led.world()
        # Duplicate public notice and invalid material premise refuse without genesis.
        badw=deepcopy(w);badw['public_notices']=deepcopy(p['evidence']['public_notices'])
        with pytest.raises(ValueError):initialize_repertoire_world(led,badw,[a],p,advisory_dependencies=deps)
        with pytest.raises(Missing):led.world()
        wrong=adult('other','Other')
        with pytest.raises(ValueError):initialize_repertoire_world(led,w,[wrong],p,advisory_dependencies=deps)
        with pytest.raises(Missing):led.world()
        res=initialize_repertoire_world(led,w,[a],p,advisory_dependencies=deps)
        assert (w,a,p)==orig
        with pytest.raises(Conflict):initialize_repertoire_world(led,w,[a],p,advisory_dependencies=deps)
        assert (w,a,p)==orig
        old=case[3].resolver.record
        case[3].resolver.record=replace(old,currentness='REVOKED')
        try:
            with pytest.raises(ValueError):verify_handoff(p,advisory_dependencies=deps)
            # Ledger retains the historically committed fictional material; no
            # retroactive deletion or renewed empirical authority follows.
            assert led.source(res['authored_history_ref'])['content']==p
            led.verify_chain()
            fresh=ResearchLedger(str(tmp_path/'refused.sqlite'))
            try:
                with pytest.raises(ValueError):initialize_repertoire_world(fresh,w,[a],p,advisory_dependencies=deps)
                with pytest.raises(Missing):fresh.world()
            finally:fresh.close()
        finally:case[3].resolver.record=old
    finally:led.close()


def test_readmitted_advice_realizes_genesis_and_keeps_unselected_unknown(tmp_path):
    from fractions import Fraction as F
    from json import dumps, loads
    from unittest.mock import patch
    from B08_ECONOMY_FIXTURE import Resolver
    from rawlsing_next import pre553_saved_durable_delivery as delivery
    from rawlsing_next import pre553_empirical_query as kernel
    src=tmp_path/'research';src.mkdir()
    case=b16.setup(src)
    demand=(b16.CELLS[:3],b16.CELLS)
    result,_,advice=b16.run(case,minimum=F(1,2),demand=demand)
    persisted=loads(dumps(result));receipt=persisted['records'][1]['advisory_dependencies'][0]
    # Use B17's actual owner entry, current authority from separately supplied
    # generated fixture records; no process-restart or production grant claim.
    left=replace(case[3],resolver=Resolver(case[3].resolver.record))
    right=replace(case[5],resolver=Resolver(case[5].resolver.record))
    a,reg,root,child=b16._authority('B16-advice')
    del advice,result
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(delivery,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        dep=delivery.readmit_country_s04_decision_advice_selected(receipt,left,right,
            left_query_ref=case[4],right_query_ref=case[6],left_event_cell='1',right_event_cell='1',
            questions=(demand,),minimum_probabilities=(F(1,2),),discovery_authority=a,
            authority_registry=reg,root_rule=root,child_rule=child,budget=1)
    assert dep.advisory_dependency()==receipt
    offers=formation_repertoire_offers(persisted,advisory_dependencies=(dep,))
    assert offers['unexamined']==[{'id':'cross-domain','state':'UNKNOWN_NOT_SELECTED'}]
    # Select a visited property alternative, not a fictional empirical claim
    # about the unvisited cross-domain inquiry.
    sl=next(s for s in offers['slices'] if s['inquiry']=='property' and len(s['offer_ids'])>=2)
    choice={'id':'relief','arena':'provision','carrier_roles':['worker','household'],
            'offer_ids':[sl['offer_ids'][0]],'public_notice_ids':['food_notice'],'interpretation':'explicit fictional alternative',
            'reproduction_channels':[{'resource':'food','provider_role':'collective','controller_role':'collective',
                'beneficiary_role':'household','cost_bearer_role':'worker','renewal_condition':'authored renewal','rule_id':'gate'}]}
    p=prepare_formation_authored_history(persisted,advisory_dependencies=(dep,),formation_choices=[choice],
        scenario_id='A18-sufficient',rationale='No invented joint',
        positions=[{'id':'position','actor':'worker','field':'relief_access','value':'admitted','effective_from':0,'effective_until':1}],
        rules=[{'id':'gate','operation':'EAT','location':'home','effective_from':0,'effective_until':1,
                'all_of':[{'kind':'RECORDED_POSITION','field':'relief_access','equals':'admitted'}]}],
        public_notices=[{'id':'food_notice','public':True,'location':'home','public_terms':['eat','available'],
                         'public_text':'Food is available here.','effective_from':0,'effective_until':20}])
    w=blank_world();w['public_notices']=[{'id':'independent','public':True,'location':'home','public_terms':['hello'],
                        'public_text':'Independent public account.','effective_from':0,'effective_until':20}]
    led=ResearchLedger(str(tmp_path/'cold-genesis.sqlite'))
    try:
        r=initialize_repertoire_world(led,w,[adult('worker','Mara')],p,advisory_dependencies=(dep,))
        sealed=led.source(r['authored_history_ref'])['content']
        assert sealed['evidence']['repertoire_offers']['unexamined']==offers['unexamined']
        assert [n['id'] for n in led.world()[1]['public_notices']]==['independent','food_notice']
        assert len(dep.selected_sources)==2 and [s['blobs_read'] for s in dep.selected_sources]==[13,13]
        led.verify_chain()
        print('B17 cold advice consumed by actual genesis; CAS 26; cross-domain unknown')
    finally:led.close()
