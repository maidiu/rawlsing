"""Detached sourcefree R5 retained reader -> actual R16 concept recursion.
Only a test fixture; generated authorities, never original-source issuance.
"""
from dataclasses import replace
from itertools import product
from pathlib import Path
import pandas as pd
import pytest
from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture
from rawlsing_next.tests.test_pre553_empirical_query import _ref,_query_authority,_branch_predicate,_query
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next.pre553_physical_decoder import PHYSICAL_METADATA_CONTRACT,PhysicalVariable
from rawlsing_next.pre553_source_backed_c11_facade import (PhysicalSlot,ResponseSlotRule,ResponseValueRule,OccurrenceRule,RowRespondentBinding,physical_value_binding_key)
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_country_numeric_carrier import build_country
from rawlsing_next.pre553_empirical_objects import semantic_hash,ExactRef,RoutingEligibilityFact
from rawlsing_next.pre553_issued_workload import NativeWorkload,IssuedWorkloadRecord,canonical,operation_jobs
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_saved_durable_delivery import execute_publish_country,open_country_product
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicResearchSession,S04DynamicQuestion,SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_physical_decoder import PhysicalMissingState
from relational_context import develop_social_concept

class Resolver:
    def __init__(self,record): self.record=record
    def resolve_current(self,ref):
        if ref!=self.record.decision_ref or self.record.scope!='TEST_ONLY_SOURCEFREE': raise ValueError('outside generated fixture')
        return self.record

@pytest.fixture
def retained(tmp_path,request):
    mode=getattr(request,'param',False); missing=mode is True; tag='B07-R16-GENERATED-'+('REBALANCED' if mode=='REBALANCED' else 'MISSING' if missing else 'COMPLETE'); fx=_fixture(tag); p=fx['projection']; names=('X','W','Y','Z','P','Q','A','B')
    # Same parity construction as inherited R16; distinct risk set S for third joint.
    vals=[]
    for x,w,y in product((0,1),repeat=3):
        for rep in range(2): vals.append([str(v) for v in (x,w,y,x^w^y,y,1^(x^w^y),y,y)]+['A'])
    if mode=='REBALANCED': vals[0][2:4]=['1','1']  # same X/W position, shift one entitlement response pair
    if missing: vals[0][4]=None  # known eligible missing property value
    qs=tuple(replace(p.questions[0],native_question_ref=_ref('QUESTION_NATIVE','B05-'+q)) for q in names)
    refs={q:b.native_question_ref for q,b in zip(names,qs)}
    people=tuple(replace(p.respondents[0],respondent_key=f'R{i}',source_native_respondent_key_ref_or_typed_absence=_ref('SOURCE_RESPONDENT',f'{tag}-R{i}')) for i in range(16))
    risks={s:_ref('RISK_SET',tag+'-'+s) for s in ('R','S')}
    route=[]
    for s in risks:
        for q in names:
            for i,r in enumerate(people):
                state='ELIGIBLE_APPLICABLE' if s=='R' or i%2==0 else 'NOT_ELIGIBLE'
                route.append(RoutingEligibilityFact(typed_state=state,authority_snapshot_refs=(fx["routing_auth"].authority_ref,),dependency_refs=(),empirical_universe_ref=fx["universe"].ref,parent_predicate_refs=(),scoped_respondent_ref=r.ref,question_or_target_ref=refs[q],risk_set_ref=risks[s],routing_rule_ref=_ref('ROUTING_RULE',f'{tag}-{s}-{q}'),applicability_state=state,routing_state=state,member_set_replay_ref=_ref('MEMBER_SET',f'{tag}-{s}-{q}'),producer_replay_locator_or_reference_root=_ref('REPLAY_ROOT',f'{tag}-{s}-{q}-{i}')))
    rules=[]
    for i,(q,b) in enumerate(zip(names,qs),1):
        occ=OccurrenceRule('0',_ref('TOPOLOGY','B05-'+q),{'kind':'SCALAR_SINGULAR','index':0})
        rules.append(ResponseSlotRule(PhysicalSlot(i,q),b,tuple(ResponseValueRule(physical_value_binding_key(v,PhysicalMissingState.OBSERVED_STORAGE_VALUE),'SUBSTANTIVE_RESPONSE',(occ,),v,fx['projection'].response_slots[0].values[0].transform_authority_ref) for v in ('0','1'))+(ResponseValueRule(physical_value_binding_key(None,PhysicalMissingState.SYSTEM_MISSING),'MISSING',(occ,)),)))
    pp=replace(p,respondents=people,row_bindings=tuple(RowRespondentBinding(i+1,r.ref) for i,r in enumerate(people)),questions=qs,response_slots=tuple(rules),routing=tuple(route),coordinate_slots=(replace(p.coordinate_slots[0],slot=PhysicalSlot(9,'G')),),weight_slots=())
    var=tuple(PhysicalVariable(i,n,None,n,{},(),{}, {}) for i,n in enumerate((*names,'G'),1))
    inc=replace(fx['incidence'],row_count=16,variables=var,_frame=pd.DataFrame(vals,columns=(*names,'G')),file_metadata={'contract_schema':PHYSICAL_METADATA_CONTRACT,'raw_layout_declarations':{},'normalized_geometry':{},'display_metadata':{},'decoder_identity':{'fixture':tag}})
    src={**fx,'qrefs':refs,'respondents':{r.respondent_key:r for r in people},'risk_refs':risks};qa=_query_authority(tag);predicate=_branch_predicate(src,qa,tag=tag)
    specs=[_query(src,qa,predicate,targets,risk=s,tag=tag+str(i)) for i,(targets,s) in enumerate([(('X','W','Y','Z'),'R'),(('X','W','P','Q'),'R'),(('X','W','A','B'),'S')])]
    cat=RuntimeObjectCatalog((*fx['authorities'],qa),(predicate,),tuple(specs),())
    req=tuple(I03ExecutionRequest(q.ref,predicate.ref) for q in specs); jobs=operation_jobs(req,());root=semantic_hash({'fixture':tag});frontier=semantic_hash({'jobs':jobs,'root':root});decision=_ref('TEST_ONLY_DECISION',tag);host='B05-test';purpose='TEST_ONLY_RETAINED_RECURSION'
    desc=dict(source_edition=inc.source_sha256,native_item_ids=list(names),release_tag=pp.instrument_release_id,routing_and_risk={'fixture':True},carrier={'kind':'COUNTRY_NUMERIC'},country_and_population={'fixture':'A'},weight_design_estimand={'measure':'RAW'},missing_and_occurrence_policy={'fixture':True},target_conditioner_roles={'joint':list(names)})
    w=NativeWorkload(decision_ref=decision,source_factory_ref=_ref('TEST_ONLY_FACTORY',tag),descriptor=canonical(desc),projection=pp,catalog=cat,requests=req,discoveries=(),original_u_root=root,expected_frontier_root=frontier)
    rec=IssuedWorkloadRecord(decision_ref=decision,source_permission_ref=_ref('TEST_ONLY_SOURCE_PERMISSION',tag),scientific_permission_refs=(_ref('TEST_ONLY_SCIENCE_PERMISSION',tag),),host=host,purpose=purpose,source_sha256=inc.source_sha256,envelope_sha256=semantic_hash(w.envelope()),original_u_root=root,expected_frontier_root=frontier,expected_jobs=jobs,currentness='CURRENT_GRANTED',scope='TEST_ONLY_SOURCEFREE',native_universe_refs=(fx['universe'].ref,));resolver=Resolver(rec)
    path=tmp_path/'country.sqlite'; products=tmp_path/'products';products.mkdir();receipt=build_country(inc,country_variable='G',country_value='A',output=path,require_current=lambda:None)
    pub=execute_publish_country(w,resolver,host=host,purpose=purpose,country_path=path,country_receipt=receipt,root_dir=products)
    assert pub.complete and pub.batch_census['unit_count']==3
    path.unlink()
    cold=open_country_product(pub.receipt.root_path,expected_root=pub.receipt.root_identity,expected_release_ref=pub.release_identity.release_ref,country_receipt=receipt,workload=w,resolver=resolver,host=host,purpose=purpose)
    inquiries={}
    for key,q,meanings in zip(('entitlement','property','authority'),specs,(('gender priority','national priority'),('property claim','redistribution'),('authority','obedience'))):
        inquiries[key]={'question':S04DynamicQuestion(q.ref,predicate.ref,0),'description':key+' fixture propositions','position_axes':(0,1),'repertoire_axes':(2,3),'axis_meanings':{0:'resources',1:'credentials',2:meanings[0],3:meanings[1]},'active_ancestry':{0:('X',),1:('W',),2:(key+'-a',),3:(key+'-b',)},'budget':3,'max_position_order':2,'min_position_n':2}
    return cold,inquiries,resolver,rec

def run(cold,inquiries,choose=None,budget=3,diagnostics=False):
    auth,reg,root,child=_authority('B05-R16'); session=S04DynamicResearchSession.from_retained_product(product=cold,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    def interpret(view):
        return {'concept':view['concept_context']['concept_before'],'rival':'different domain-specific organization','question':'Where does it fracture?','preferred_axis':next(iter(view['eligible_extension_axes']),None)}
    def revise(view,proposal,motifs):
        return {'interpretation':'sample-only rival','remaining_question':'different joint?','recipient_possibility':'keep rival open'}
    def develop(view):
        key=view['inquiry'];positive=any(r['candidates'] and r['candidates'][0]['gap']!=[0,1] for r in view['evidence']['records'])
        if view['evidence']['baseline_state']=='OBSERVED_FULL_CASE_SUPPORT':
            assert positive==(key!='authority'),(key,positive)
        else:
            assert not positive
            assert not view['evidence']['baseline']
        nxt={'entitlement':'property','property':'authority','authority':None}[key]
        if choose is not None:nxt=choose(view)
        supported=view['evidence']['baseline_state']=='OBSERVED_FULL_CASE_SUPPORT'
        return {'concept':key+' scoped','rival':'unified privilege','disposition':({'entitlement':'REVISE','property':'FRACTURE','authority':'NEGATE'}[key] if supported else 'UNRESOLVED'),'reason':('sample-specific evidence' if supported else 'held observation; no negative claim'),'measurement_question':'Does the next domain differ?','next_inquiry':nxt}
    with session:
        out=develop_social_concept(session,inquiries=inquiries,seed='entitlement',initial_concept='universal exclusion',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=budget,interpret=interpret,revise=revise,develop=develop,observation_diagnostics=diagnostics)
        stats=session.stats()
    return out,stats

def test_actual_retained_recursive_selection(retained):
    cold,menu,_,_=retained
    out,stats=run(cold,menu)
    assert [r['inquiry'] for r in out['records']]==['entitlement','property','authority']
    assert [r['development']['disposition'] for r in out['records']]==['REVISE','FRACTURE','NEGATE']
    assert out['records'][1]['cohort_comparisons'][0]['material']['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
    assert all(c['material']['state']=='DIFFERENT_ACTUAL_RESPONDENT_COHORTS__NO_NAIVE_RATE_COMPARISON' for c in out['records'][2]['cohort_comparisons'])
    assert out['pooled_joint'] is None and not out['global_negative_claim'] and not out['unexamined']
    assert out['inquiry_source_mode']=='RETAINED_SOURCEFREE_ONLY__NO_NEW_I03'
    assert stats['retained_s04_reads']==3 and stats['original_native_i03_queries_executed']==0
    print('R16 retained route: 3 retained reads, 0 new I03; 16/16/8 cohort sizes')

def test_actual_alternate_and_budget(retained):
    cold,menu,_,_=retained
    out,stats=run(cold,menu,choose=lambda v:'authority' if v['inquiry']=='entitlement' else None)
    assert [r['inquiry'] for r in out['records']]==['entitlement','authority']
    assert out['unexamined']==[{'id':'property','state':'UNKNOWN_NOT_SELECTED'}]
    assert stats['retained_s04_reads']==2
    out,stats=run(cold,menu,budget=1)
    assert out['scheduler_state']=='PARTIAL_BUDGET_EXHAUSTED'
    assert out['unexamined']==[{'id':'authority','state':'UNKNOWN_NOT_SELECTED'},{'id':'property','state':'UNKNOWN_SCHEDULED'}]
    assert stats['retained_s04_reads']==1

def test_retained_scope_negatives(retained):
    cold,menu,resolver,record=retained
    with pytest.raises(ValueError,match='unvisited offered inquiry'):
        run(cold,menu,choose=lambda v:'invented')
    with pytest.raises(ValueError):S04DynamicResearchSession.from_retained_product(product=cold,sourcefree_origin_assertion='ORIGINAL')
    session=S04DynamicResearchSession.from_retained_product(product=cold,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    q=menu['entitlement']['question']
    with session,pytest.raises(ValueError):session.ask(replace(q,predicate_ref=_ref('predicate','wrong')))
    with session,pytest.raises(ValueError):session.ask(replace(q,query_ref=_ref('query','unretained')))
    def revoke(view):
        resolver.record=replace(record,currentness='REVOKED');return None
    with pytest.raises(ValueError):run(cold,menu,choose=revoke)

@pytest.mark.parametrize('retained,expected_held',[(False,False),(True,True)],indirect=['retained'])
def test_actual_observation_diagnostics_change_next_inquiry(retained,expected_held):
    cold,menu,_,_=retained; seen=[]
    def choose(view):
        d=view['evidence']['observation_diagnostics']; seen.append((view['inquiry'],d))
        assert 'verified_eligible_member_set_sha256' not in str(d)
        assert d['source_frame_population_n'] is None and d['observed_route_and_nonresponse_cause'] is None
        if view['inquiry']=='entitlement': return 'property'
        if view['inquiry']=='property': return 'authority' if d['state']=='OBSERVED_FULL_CASE_COHORT__DESCRIPTIVE_ONLY' else None
        return None
    out,stats=run(cold,menu,choose=choose,diagnostics=True)
    property_obs=seen[1][1]
    assert property_obs['i03_risk_member_extent_n']==16
    assert property_obs['i03_known_true_condition_n']==16
    held=property_obs['state']=='ORIGINAL_I03_NONPOSITIVE__COHORT_NOT_QUALIFIED'
    assert held is expected_held
    assert property_obs['i03_resolved_joint_n']==(15 if held else 16)
    assert stats['retained_s04_reads']==(2 if held else 3)
    assert out['records'][1]['observation_diagnostics']==property_obs
    if held:
        assert out['records'][1]['development']['disposition']=='UNRESOLVED'
        assert out['unexamined']==[{'id':'authority','state':'UNKNOWN_NOT_SELECTED'}]
        assert out['records'][1]['local_discovery']['baseline']['material']['complete_output_cells']==[]
    print('observation diagnostics:',property_obs['state'],property_obs['i03_resolved_joint_n'], 'selected', [x[0] for x in seen])
