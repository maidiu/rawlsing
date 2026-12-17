"""Independent generated-source court: sufficient capital vs irreducible new joint.
Uses the actual R5 S2F reader, S04/DHIKR, R16/R17 and separately issued I03.
No original-source authority, population estimates, sourcefree-to-native promotion.
"""
from dataclasses import replace
from time import perf_counter
from itertools import product
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from rawlsing_next.pre553_s04_observed_research import compare_s04_observation_scopes
from rawlsing_next.pre553_s04_dhikr_comparative import DHIKRComparisonRequest
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicQuestion,S04DynamicResearchSession,SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from relational_context import develop_social_concept
from authored_world_handoff import formation_repertoire_offers
from rawlsing_next.pre553_empirical_objects import ExactRef

@pytest.fixture(scope='module')
def estates(tmp_path_factory):
    return {mode:acquire(tmp_path_factory.mktemp(mode),mode) for mode in ('ALIGNED','OPPOSED','MISSING')}

def basis(e,k='entitlement'):return e['menu'][k]['question'].query_ref

def counts(a):return {tuple(c['output_states']):c['raw_count'] for c in a.material()['complete_output_cells']}

def observed(e,k):
    m=e['cold'].read_s04(basis(e,k)).first_consumer.knowledge.material()
    return (m['state'],m['target_domains'],m['complete_cells'],m['raw_eligible_condition_denominator'],m['raw_fully_resolved_joint_n'])

def test_all_acquired_marginals_identical_but_joint_not_identified(estates):
    a,b=estates['ALIGNED'],estates['OPPOSED']
    assert a['record'].source_sha256!=b['record'].source_sha256
    for k in a['menu']:assert observed(a,k)==observed(b,k),k
    for e in (a,b):
        r=e['refs'];c=e['cold'];q=basis(e)
        x=c.read_s04(q);y=c.read_s04(basis(e,'property'))
        assert compare_s04_observation_scopes(x.observation_scope,y.observation_scope).material()['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
        miss=c.project_retained_questions(q,[((r['Y'],r['P']),{r['X']:'0',r['W']:'0'})])[0]
        assert miss['route']=='NO_SINGLE_RETAINED_JOINT__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED' and miss['answer'] is None
    print('three retained complete joint bodies identical across generated estates; cross Y/P unidentified despite exact same-cohort within each')

def test_routes_exact_reverse_other_joint_zero_and_scope(estates):
    e=estates['ALIGNED'];r=e['refs'];c=e['cold'];q=basis(e)
    demands=[((r['Y'],),{r['X']:'0'}),((r['X'],),{r['Y']:'1'}),((r['P'],),{r['W']:'1'}),
             ((r['Y'],),{r['X']:'0'}),((r['Y'],),{r['X']:'0',r['W']:'0',r['Z']:'1'}),
             ((r['A'],),{r['X']:'0'}),((r['Y'],r['P']),{})]
    got=c.project_retained_questions(q,demands)
    assert [x['route'] for x in got]==['EXACT_RETAINED_PROJECTION']*5+['COVERING_JOINT_NOT_COMPATIBLE__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED','NO_SINGLE_RETAINED_JOINT__FURTHER_AUTHORIZED_EVIDENCE_REQUIRED']
    assert got[2]['selected_query_ref']==basis(e,'property')
    assert got[0]['answer'] is got[3]['answer']
    for x in got[:5]:
        ans=x['answer'];rq=x['demand'];out=tuple(ExactRef(**v) for v in rq['output_refs']);cond={ExactRef(**v['ref']):v['value'] for v in rq['conditions']}
        assert ans.ref==c.joint_workspace(x['selected_query_ref']).query_by_refs(out,cond).ref
        assert x['cohort_comparison'].material()['identical_known_true_respondent_set'] is True
    assert counts(got[4]['answer'])=={('0',):0,('1',):2}
    assert all(x['new_i03_executions']==0 for x in got)
    assert c.project_retained_questions(q,[ ((),{r['X']:'0',r['W']:'0',r['Y']:'0',r['Z']:'1'})])[0]['answer'].material()['state']=='ZERO_WITHIN_RESOLVED_FULL_CASES'
    print('5 exact answers (4 distinct), one mismatched risk, one absent cross-joint; exact source-owner receipts; supported zero retained')

def test_held_and_malformed_demand_and_revocation(estates):
    e=estates['MISSING'];r=e['refs'];c=e['cold'];q=basis(e)
    held=c.project_retained_questions(q,[((r['P'],),{r['X']:'0'})])[0]
    assert held['answer'] is None and held['route'].startswith('COVERING_JOINT_NOT_COMPATIBLE')
    assert held['rejected_covering_queries'][0][2]=='UNRESOLVED_OR_HELD_COHORT__NO_MEMBERSHIP_COMPARISON'
    assert c.project_retained_questions(basis(e,'property'),[((r['Y'],),{})])[0]['route']=='BASIS_HELD__NO_POSITIVE_COMPOSITION'
    with pytest.raises(ValueError):c.project_retained_questions(q,[((r['Y'],),{r['Y']:'0'})])
    with pytest.raises(ValueError):c.project_retained_questions(q,[((r['Y'],r['Y']),{})])
    with pytest.raises(ValueError):c.project_retained_questions(q,[((r['Y'],),{r['X']:'invalid'})])
    resolver=e['resolver']; orig=resolver.resolve_current;calls=0
    def revoke(ref):
        nonlocal calls
        calls+=1
        return replace(orig(ref),currentness='REVOKED') if calls>=7 else orig(ref)
    resolver.resolve_current=revoke
    try:
        with pytest.raises(ValueError):c.project_retained_questions(q,[((r['Y'],),{}),((r['Y'],),{})])
    finally:resolver.resolve_current=orig
    print('held candidate and held basis never become positive; invalid axes/domain and mid-batch revocation refused')

def test_actual_dhikr_same_evidence_and_distinct_question(estates):
    results=[]
    for mode in ('ALIGNED','OPPOSED'):
        e=estates[mode];c=e['cold'];w=c.joint_workspace(basis(e));
        m=w.compare_dhikr(DHIKRComparisonRequest(target_axis=2,predictor_axes=(0,1,3),max_depth=2,max_interaction_order=3)).material()
        results.append(m)
    # Same initial evidence cannot distinguish the cross-domain alternatives.
    # Exact source refs differ; all other DHIKR method/results (incl nodes) agree.
    excluded={'source_fact_ref','source_knowledge_ref','source_query_ref','source_release_ref','source_risk_set_ref'}
    assert {k:v for k,v in results[0].items() if k not in excluded}=={k:v for k,v in results[1].items() if k not in excluded}
    assert results[0]['no_new_I03_or_source_reads'] is True
    assert results[0]['nodes']
    print('actual DHIKR comparative output: all non-source-identity fields identical, including the complete recursive node results')

def propose_cross_domain(e):
    auth,reg,root,child=_authority('B08-SEMANTIC-QUESTION');session=S04DynamicResearchSession.from_retained_product(product=e['cold'],sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    def interpret(view):return {'concept':view['concept_context']['concept_before'],'rival':'domain-specific organization','question':'Which relation is missing?','preferred_axis':next(iter(view['eligible_extension_axes']),None)}
    def revise(view,proposal,motifs):return {'interpretation':'sample-only alternative','remaining_question':'Does it travel between domains?','recipient_possibility':'keep contrast open'}
    def develop(view):
        assert view['evidence']['baseline_state']=='OBSERVED_FULL_CASE_SUPPORT'
        first=view['inquiry']=='entitlement'
        if not first:assert view['cohort_relations'][0]['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
        return dict(concept='domain-specific organization',rival='one general disposition',disposition='REVISE' if first else 'UNRESOLVED',reason='local joints only, not cross-domain co-possession',measurement_question='Does property differ?' if first else 'Does entitlement co-occur with property claim at the same exact position?',next_inquiry='property' if first else None)
    with session:
        out=develop_social_concept(session,inquiries={k:e['menu'][k] for k in ('entitlement','property')},seed='entitlement',initial_concept='one general disposition',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=2,interpret=interpret,revise=revise,develop=develop,observation_diagnostics=True)
        assert session.stats()['retained_s04_reads']==2 and session.stats()['original_native_i03_queries_executed']==0
    return out

@pytest.fixture(scope='module')
def fresh(estates):
    out={}
    for mode in ('ALIGNED','OPPOSED'):
        e=estates[mode]; r=e['refs']; old=e['cold']
        proposal=propose_cross_domain(e)
        assert proposal['records'][-1]['development']['measurement_question']=='Does entitlement co-occur with property claim at the same exact position?'
        demand=((r['Y'],r['P']),{r['X']:'0',r['W']:'0'})
        # Explicit test-only translation of the proposed semantic question to
        # existing exact source targets. No free-text or LLM authority grant.
        assert old.project_retained_questions(basis(e),[demand])[0]['answer'] is None
        c,q,seconds=issue_followup(e)
        assert c.batch_census['i03_fact_count']==1
        r=e['refs']; m=c.joint_workspace(q.ref).query_by_refs((r['Y'],r['P']),{r['X']:'0',r['W']:'0'}).material()
        e['path'].unlink()
        out[mode]=(c,q,seconds,m)
    return out

def concept_after_new_query(e,c,q):
    auth,reg,root,child=_authority('B08-CROSS-DOMAIN');session=S04DynamicResearchSession.from_retained_product(product=c,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    spec=dict(e['menu']['entitlement'],question=S04DynamicQuestion(q.ref,e['predicate'].ref,0),description='Does entitlement co-occur with property claim?',axis_meanings={0:'resources',1:'credentials',2:'entitlement',3:'property claim'},active_ancestry={0:('X',),1:('W',),2:('Y',),3:('P',)})
    def interpret(view):return {'concept':view['concept_context']['concept_before'],'rival':'cross-domain opposition','question':'What changes with position?','preferred_axis':next(iter(view['eligible_extension_axes']),None)}
    def revise(view,proposal,motifs):return {'interpretation':'sample-only cross-domain evidence','remaining_question':'What independently organizes these relations?','recipient_possibility':'retain both motives'}
    def develop(view):
        cells=view['evidence']['baseline']; assert cells
        # Baseline is actual two-axis Y/P projection, not individual answers.
        aligned=sum(x['raw_count'] for x in cells if x['output_states'][0]==x['output_states'][1]); opposed=sum(x['raw_count'] for x in cells if x['output_states'][0]!=x['output_states'][1]);assert aligned+opposed==16
        return dict(concept='aligned repertoire' if aligned>opposed else 'contradictory repertoire',rival='the opposite relation',disposition='RETAIN' if aligned>opposed else 'FRACTURE',reason='actual newly issued same-person joint',measurement_question='Which independently evidenced institutions reproduce it?',next_inquiry=None)
    with session:
        out=develop_social_concept(session,inquiries={'cross-domain':spec},seed='cross-domain',initial_concept='one generalized disposition',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=1,interpret=interpret,revise=revise,develop=develop,observation_diagnostics=True)
        assert session.stats()['original_native_i03_queries_executed']==0
    return out

def test_fresh_issued_joint_changes_concept_and_actual_r17_offers(estates,fresh):
    expected=[{('0','0'):2,('0','1'):0,('1','0'):0,('1','1'):2},{('0','0'):0,('0','1'):2,('1','0'):2,('1','1'):0}]
    for (mode,(c,q,seconds,m)),want in zip(fresh.items(),expected):
        assert {tuple(x['output_states']):x['raw_count'] for x in m['complete_output_cells']}==want
        e=estates[mode]; assert not e['path'].exists()
        co=concept_after_new_query(e,c,q)
        assert co['concept']==('aligned repertoire' if mode=='ALIGNED' else 'contradictory repertoire')
        o=formation_repertoire_offers(co)
        sl=next(s for s in o['slices'] if len(s['position_axes'])==2 and [v['value'] for v in s['conditions']]==['0','0'])
        opts=[x for x in o['offers'] if x['id'] in sl['offer_ids']]
        assert {tuple(x['motif']):x['raw_count'] for x in opts}=={k:v for k,v in want.items() if v}
        print('new exact query',mode,'fresh I03',c.batch_census['i03_fact_count'],'fresh seconds',round(seconds,4),'concept',co['concept'],'R17',[(x['motif'],x['raw_count']) for x in opts])


def test_new_capital_reusable_across_independent_retained_products(estates,fresh):
    for mode,(new,q,_,m) in fresh.items():
        e=estates[mode];r=e['refs'];old=e['cold'];base=basis(e)
        demand=((r['Y'],r['P']),{r['X']:'0',r['W']:'0'})
        assert old.project_retained_questions(base,[demand])[0]['answer'] is None
        # Even after original physical carrier removal, the new I03 product
        # can become a means of inquiry in the OLD cohort's next activity.
        assert not e['path'].exists()
        result=old.project_retained_questions(base,[demand],additional_products=(new,))[0]
        assert result['route']=='EXACT_RETAINED_PROJECTION'
        assert result['selected_query_ref']==q.ref
        assert result['selected_product_root']==new._closure.root_identity
        assert result['answer'].material()==m
        assert result['cohort_comparison'].material()['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
        assert result['new_i03_executions']==0
        foreign=fresh['OPPOSED' if mode=='ALIGNED' else 'ALIGNED'][0]
        assert old.project_retained_questions(base,[demand],additional_products=(foreign,))[0]['answer'] is None
        # A revoked newly acquired product is not reusable capital, even
        # when its exact old answer is cached in that process.
        resolver=new._resolver; prior=resolver.record
        resolver.record=replace(prior,currentness='REVOKED')
        try:
            with pytest.raises(ValueError):old.project_retained_questions(base,[demand],additional_products=(new,))
        finally:resolver.record=prior
    print('fresh product becomes reusable within original exact cohort across separately admitted archives; foreign and revoked product refused')


def test_retained_fresh_joint_reaches_actual_c6_entrances(estates,fresh):
    from types import SimpleNamespace
    from rawlsing_next.pre553_s04_cold_custody import SOURCEFREE_ASSERTION
    from rawlsing_next.pre553_s04_field_forge_v3_bridge import build_empirical_field_forge_v3_handoff
    from rawlsing_next.pre553_ff_prev3_possibility_navigation import run_v3_sourcefree_context_path
    from rawlsing_next.pre553_c6_seam_contextual_entrances import (ENTRY_PARENT,ENTRY_NADIA,
        assemble_c6_contextual_entrance, replay_c6_contextual_entrance,as_nonissuing_world_conditioned_prefix,HELD_WORLD_STATE)
    from rawlsing_next.pre553_world_conditioned_progressive_service import consume_world_conditioned_prefixes
    from rawlsing_next.pre553_empirical_objects import ExactRef, semantic_hash
    from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
    def selected_world_catalog():
        ref=lambda k:ExactRef(k,'urn:test:B08:C6:'+k,semantic_hash(['B08-C6',k]))
        universe=SimpleNamespace(ref=ref('universe'),field_or_reference_time='2026',sampling_geography='synthetic')
        catalog=SelectedWorldCatalog({'source':{'universe':universe,'release_ref':ref('release'),
            'risk_refs':{'R':ref('risk')}},'rows_hash':semantic_hash('B08-C6-rows'),'publication':'2026-03-01'},
            structural_revision=True,sanction_revision=True)
        return catalog,catalog.select(valid_at='2026-09-01',published_asof='2026-09-01')
    for mode,(c,q,_,_) in fresh.items():
        c._live(); assert not estates[mode]['path'].exists()
        ret=c.read_s04(q.ref,conditioner_index=0)
        build=build_empirical_field_forge_v3_handoff(query=q,execution=ret.first_consumer.execution,
            comparison_request=DHIKRComparisonRequest(target_axis=2,predictor_axes=(0,1,3),max_depth=2),conditioner_index=0,sourcefree_origin_assertion=SOURCEFREE_ASSERTION)
        assert build.first_consumer.knowledge.ref==ret.first_consumer.knowledge.ref
        path=run_v3_sourcefree_context_path(envelope=build.envelope,external_pin=build.external_pin,
            starting_conditions={},steps=((0,'0'),(1,'0')),seed=19)
        for entrance in (ENTRY_PARENT,ENTRY_NADIA):
            packet=assemble_c6_contextual_entrance(envelope=build.envelope,external_pin=build.external_pin,path=path,entrance=entrance,slot='fictional-slot',min_disclosure_cell_n=2)
            m=packet.material();print('C6',mode,entrance,'cell',[x['candidate_state'] for x in m['hypothetical_joint_configuration']],'n',m['original_selected_cell_n_if_disclosable'])
            assert m['whole_case_state']=='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON'
            assert m['conditioned_raw_n_if_disclosable']==4 and m['original_selected_cell_n_if_disclosable']==2
            assert m['no_additional_i03_queries'] and m['actor_state_transition'] is None and m['world_or_actor_issuer'] is None
            cell=m['hypothetical_joint_configuration']
            assert [x['source_dimension'] for x in cell]==[0,1,2,3]
            assert (cell[2]['candidate_state']==cell[3]['candidate_state'])==(mode=='ALIGNED')
            prefix=as_nonissuing_world_conditioned_prefix(receipt=packet,envelope=build.envelope,external_pin=build.external_pin,path=path,expected_receipt_ref=packet.ref)
            assert prefix.step['state']==HELD_WORLD_STATE and prefix.step['cells']==[]
            catalog,snapshot=selected_world_catalog()
            out=consume_world_conditioned_prefixes(snapshot=snapshot,catalog=catalog,prefixes=(prefix,))[0]
            assert out.native_material['state']==HELD_WORLD_STATE
            assert out.native_material['structural_routes']=={} and out.native_material['route_probability'] is None
            assert out.native_material['typed_unavailable_reason']=='PREFIX_NOT_EXACT_SUPPORTED'
        c._live()


def test_economy_actual_fresh_i03_or_reuse(tmp_path):
    import json,statistics
    e=acquire(tmp_path,'ALIGNED');c=e['cold'];r=e['refs'];q=basis(e)
    pairs=[('Y','X'),('Z','W'),('Y','Z'),('X','W'),('P','W'),('Q','X'),('P','Q'),('Q','W')]
    demands=[(tuple(r[a] for a in pair),{}) for pair in pairs]
    repeats=100
    times=[]
    for _ in range(3):
        t=perf_counter();ans=c.project_retained_questions(q,demands,max_workspaces=1);times.append(perf_counter()-t)
    assert all(x['route']=='EXACT_RETAINED_PROJECTION' for x in ans)
    roomy=c.project_retained_questions(q,demands,max_workspaces=16)
    assert [x['answer'].ref for x in ans]==[x['answer'].ref for x in roomy]
    t=perf_counter(); repeated=c.project_retained_questions(q,(demands*repeats)[:100],max_workspaces=1); batch100=perf_counter()-t
    assert len(repeated)==100 and len({x['answer'].ref for x in repeated})==8
    fresh_seconds=0;fresh_n=0
    for pair,answer in zip(pairs,ans):
        separate,new,seconds=issue_followup(e,targets=pair);fresh_n+=separate.batch_census['i03_fact_count'];fresh_seconds+=seconds
        other=separate.joint_workspace(new.ref).query_by_refs(tuple(r[x] for x in pair),{})
        assert counts(other)==counts(answer['answer'])
        assert other.material()['raw_selected_full_case_n']==answer['answer'].material()['raw_selected_full_case_n']==16
        assert other.ref!=answer['answer'].ref  # never counterfeit a native I03 or receipt identity
    e['path'].unlink()
    after=sum(f.stat().st_size for f in e['products'].rglob('*') if f.is_file())
    metric={'generated_cases':16,'initial_i03_count':3,'initial_acquisition_publish_seconds':round(e['acquisition_seconds'],6),'initial_retained_product_bytes':e['retained_bytes'],
        'distinct_new_questions':8,'retained_projection_median_seconds':round(statistics.median(times),6),'retained_projection_new_i03':0,
        'fresh_i03_count':fresh_n,'fresh_execute_publish_sum_seconds':round(fresh_seconds,6),'fresh_additional_archive_bytes':after-e['retained_bytes'],
        'repeated_question_count':100,'repeated_distinct_answers':8,'retained_batch100_seconds':round(batch100,6),'new_i03_for_batch100':0,
        'timing_scope':'small local generated fixture, retained route versus actual distinct I03 execute+durable publication (not isolated kernel, not native35 prediction)'}
    print('B08_ECONOMY_METRIC '+json.dumps(metric,sort_keys=True))
    assert fresh_n==8
