"""Exact A18/B17 -> actual incumbent runtime, fictional generated inputs only."""
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import pytest
from A18_GENESIS_COURT import cases, packet
from authored_world_handoff import (initialize_repertoire_world,
    initialize_repertoire_family, verify_handoff)
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.storage import Conflict, Missing
from um_sorok_organism.types import blank_world, adult, newborn
from um_sorok_organism.semantics import (CallbackLLMProvider,
    HeuristicSemanticProvider, ValidatingSemanticService)


def test_committed_rupture_reconstitutes_future_activity(tmp_path,cases):
    """Matched independently authored material history, no new empirical use."""
    case,out,deps=cases[0]
    snapshots={}; results={}; paths={}
    for access in ('admitted','excluded'):
        path=tmp_path/(access+'.sqlite'); paths[access]=path
        r=ConstitutiveRuntime(str(path))
        p=packet(out,deps,access)
        try:
            start=initialize_repertoire_world(r.ledger,blank_world(),[adult('worker','Mara')],p,advisory_dependencies=deps)
            assert r.verify()['valid']
        finally:r.close()
        # Continuing fictional history is not re-admission of a research grant.
        # After genesis, the actual source authority is revoked. No re-query.
        old=case[3].resolver.record
        case[3].resolver.record=replace(old,currentness='REVOKED')
        try:
            with pytest.raises(ValueError):verify_handoff(p,advisory_dependencies=deps)
            r=ConstitutiveRuntime(str(path))
            from rawlsing_next import pre553_saved_durable_delivery as d
            from rawlsing_next import pre553_empirical_query as k
            with patch.object(k,'execute_empirical_query',side_effect=AssertionError('new I03')), \
                    patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
                first=[r.step('worker','EAT') for _ in range(3)]
                assert all(x['selection_grade']=='INJECTED_NOT_NATIVE_ACTOR_CHOICE' for x in first)
                assert [x['status'] for x in first]==(['PERFORMED']*3 if access=='admitted' else ['BLOCKED','BLOCKED','PERFORMED'])
                a=r.ledger.actor('worker')[1]
                assert len(a['lived_genesis_episodes'])==3
                if access=='excluded':
                    assert len(a['possible_ends'])==1
                    end=a['possible_ends'][0]
                    assert end['status']=='POSSIBLE_NOT_ACQUIRED_MOTIVE'
                    assert end['genesis_family']=='SENSED_INTERRUPTION_THEN_RELIEF'
                    assert end['relieved_bodily_axis']=='nutrition'
                    assert len(set(end['source_event_refs']))==2
                else:
                    assert not a['possible_ends']
                # Reopen at the developmental boundary. No injection after clock 3.
                r.close();r=ConstitutiveRuntime(str(path))
                later=[r.step('worker') for _ in range(24)]
                assert all(x['selection_grade']=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' for x in later)
                actor=r.ledger.actor('worker')[1];world=r.ledger.world()[1]
                assert world['clock']==27 and len(actor['lived_genesis_episodes'])==27
                assert r.ledger.source(start['authored_history_ref'])['content']==p
                assert r.verify()['events']==28 and r.verify()['valid']
                events=r.ledger.events()
                assert [x['clock'] for x in events]==list(range(28))
                assert all(x['kind']=='ACTOR_LIFE_TRANSITION' for x in events[1:])
                snapshots[access]=(actor,world,events)
                results[access]=later
        finally:
            r.close();case[3].resolver.record=old
    aa,aw,_=snapshots['admitted'];ea,ew,ee=snapshots['excluded']
    assert not aa['possible_ends'] and not aa['projects']
    assert len(ea['possible_ends'])>=1 and len(ea['projects'])>=1
    assert not any(x['attempt']=='EAT' for x in results['admitted'])
    assert [x['clock'] for x in results['excluded'] if x['attempt']=='EAT']==[25,26,27]
    # The causal claim is bounded to the actual matched fixture and policy.
    # Inspect the first later EAT's actual operative selection and experience.
    e=ee[25]['envelope']['payload'];sel=e['attempt']['practical_selection']
    assert sel['selected_project_refs'] and e['private_actor_experience_receipts']['worker']['status']=='PERFORMED'
    assert e['private_pre_event_psychodynamics']['worker']['not_an_actor_self_account']
    # First recruited end is cross-axis rest, NOT a proven nutrition motive.
    # The originally acquired nutrition end is taken up only after that later
    # food occurrence and selected by actual policy at clocks 26 and 27.
    nutrition=next(x for x in ea['possible_ends'] if x['origin_clock']==3)
    assert nutrition['relieved_bodily_axis']=='nutrition'
    pr=next(x for x in ea['projects'] if x['possible_end_ref']==nutrition['id'])
    assert pr['takeup_evidence']['later_event']==ee[25]['envelope']['payload']['objective_ref']
    for clock in (26,27):
        pe=ee[clock]['envelope']['payload']
        assert pe['attempt']['practical_selection']['selected_project_refs']==[pr['id']]
        assert pe['attempt']['purpose_selection']['not_claimed_fulfillment']
    assert 'rest' in e['attempt']['purpose_selection']['practical_object']
    print('actual 54 committed life transitions, two reopened worlds; excluded later EAT clocks 25/26/27, projects',len(ea['projects']), 'versus',len(aa['projects']))
    print('first later EAT selected projects',sel['selected_project_refs'])


def sources():
    return [('worker','Mara',{'source_grade':'REPRESENTATIVE_TEST_FIXTURE','source_ref':'fixture:independent-mara',
                'answers':{'work':'collective'},'fictional_seed':{'projects':[{'object':'sustain body','means':['EAT'],'priority':.5}]}}),
            ('other','Ilya',{'source_grade':'EXPLICIT_FICTIONAL_HISTORICAL_INPUT','source_ref':'fixture:independent-ilya',
                'input_kind':'THIN_BIOGRAPHY','biographical_context':{'fictional':'different adult history'},
                'fictional_seed':{'projects':[{'object':'rest after work','means':['REST'],'priority':.5}]}})]


def test_family_realization_uses_existing_adult_and_child_entrances(tmp_path,cases):
    _,out,deps=cases[0];p=packet(out,deps,'admitted');w=blank_world();ps=sources()
    orig=deepcopy((w,p,ps));seen=[];fallback=HeuristicSemanticProvider()
    def model(task,request):
        if task=='adult_constructor':seen.append(deepcopy(request))
        return fallback.propose(task,request)
    r=ConstitutiveRuntime(str(tmp_path/'family.sqlite'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
    try:
        result=initialize_repertoire_family(r,w,p,parent_packets=ps,child_id='nadia',child_name='Nadia',advisory_dependencies=deps)
        assert (w,p,ps)==orig and result['actors']==['worker','other','nadia']
        assert [x['actor_id'] for x in seen]==['worker','other']
        assert [x['pseudo_respondent'] for x in seen]==[x[2] for x in ps]
        assert all('concept_inquiry' not in x and 'repertoire_offers' not in x for x in seen)
        actors=r.ledger.actors();assert actors['nadia']==newborn('nadia','Nadia')
        assert actors['worker']['forms'] and actors['other']['projects']
        assert actors['worker']['initialization']['not_real_respondent_psyche']
        assert r.ledger.source('fictional_source:worker')['content']==ps[0][2]
        assert r.ledger.source('fictional_source:other')['content']==ps[1][2]
        assert r.ledger.source(result['authored_history_ref'])['content']==p
        assert r.verify()['source_seals_verified']==4
        with pytest.raises(Conflict):initialize_repertoire_family(r,w,p,parent_packets=ps,child_id='nadia',child_name='Nadia',advisory_dependencies=deps)
        assert len(seen)==2
        # Actual continuing runtime, not an alternative simulator. External
        # attempt remains distinct from later child's actor-selected activity.
        a=r.step('worker','EAT');b=r.step('nadia')
        assert a['status']=='PERFORMED' and a['clock']==1 and b['clock']==2
        assert b['selection_grade']=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
        assert r.verify()['valid'] and r.verify()['events']==3
        assert r.ledger.world()[1]['institutions']['hall_board']['members']==[]
        assert r.ledger.actor('nadia')[1]['age_days']==0
        print('family: two independent constructor packets, open newborn, 4 atomic source seals, 2 actual life transitions')
    finally:r.close()


def test_family_refuses_authority_drift_before_genesis(tmp_path,cases):
    case,out,deps=cases[0];p=packet(out,deps,'admitted');w=blank_world();ps=sources();orig=deepcopy((w,p,ps))
    old=case[3].resolver.record;calls=[];fallback=HeuristicSemanticProvider()
    def model(task,request):
        if task=='adult_constructor':
            calls.append(request['actor_id'])
            case[3].resolver.record=replace(old,currentness='REVOKED')
        return fallback.propose(task,request)
    r=ConstitutiveRuntime(str(tmp_path/'family-refuse.sqlite'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
    try:
        with pytest.raises(ValueError):initialize_repertoire_family(r,w,p,parent_packets=ps,child_id='worker',child_name='Nadia',advisory_dependencies=deps)
        assert not calls
        with pytest.raises(ValueError):initialize_repertoire_family(r,w,p,parent_packets=ps,child_id='nadia',child_name='Nadia')
        assert not calls
        foreign=deepcopy(ps);foreign[0][2]['source_grade']='ORIGINAL_NATIVE'
        with pytest.raises(ValueError):initialize_repertoire_family(r,w,p,parent_packets=foreign,child_id='nadia',child_name='Nadia',advisory_dependencies=deps)
        assert not calls
        with pytest.raises(ValueError):initialize_repertoire_family(r,w,p,parent_packets=ps,child_id='nadia',child_name='Nadia',advisory_dependencies=deps)
        assert calls==["worker"] # revocation prevents further construction and commit
        assert (w,p,ps)==orig
        with pytest.raises(Missing):r.ledger.world()
        assert r.ledger.events()==[] and not r.ledger.actors()
    finally:case[3].resolver.record=old;r.close()
