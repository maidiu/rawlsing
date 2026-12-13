"""Actual FF R16, retained selected S2F, B14 research advice; generated only."""
from dataclasses import replace
from fractions import Fraction as F
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from B10_SELECTED_ROUTING_COURT import source,basis
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicResearchSession,S04DynamicQuestion,SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority,_ref
from rawlsing_next import pre553_saved_durable_delivery as d
from rawlsing_next import pre553_empirical_query as kernel
from relational_context import develop_social_concept

CELLS=('A_AND_B','A_ONLY','B_ONLY','NEITHER')

def setup(path,mode=False):
    e=acquire(path,mode)
    a,aq,_=issue_followup(e,targets=('Y',));b,bq,_=issue_followup(e,targets=('P',))
    j,jq,_=issue_followup(e,targets=('X','W','Y','P'))
    menu={k:e['menu'][k] for k in ('entitlement','property')}
    menu['cross-domain']=dict(menu['entitlement'],question=S04DynamicQuestion(jq.ref,e['predicate'].ref,0),description='Cross-domain co-possession',axis_meanings={0:'resources',1:'credentials',2:'entitlement',3:'property claim'},active_ancestry={0:('X',),1:('W',),2:('Y',),3:('P',)})
    base=source(e);extra=source(e,j)
    plan=tuple((x['question'].query_ref,base if k!='cross-domain' else extra) for k,x in menu.items())
    e['path'].unlink()
    return e,menu,plan,source(e,a),aq.ref,source(e,b),bq.ref

def session(plan):
    return S04DynamicResearchSession.from_selected_products(query_sources=plan,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)

def run(case, demand, minimum, *, plan=None, budget=3, revoke=False):
    e,menu,original,left,lref,right,rref=case
    s=session(original if plan is None else plan)
    auth,reg,root,child=_authority('B15-concept')
    qa,qr,qroot,qchild=_authority('B15-sufficiency')
    decisions=[]
    def interpret(view):
        return dict(concept=view['concept_context']['concept_before'],rival='domain-specific relation',question='What contrasts persist?',preferred_axis=next(iter(view['eligible_extension_axes']),None))
    def revise(view,proposal,motifs):
        return dict(interpretation='source-local contrast',remaining_question='Does it travel?',recipient_possibility='retain alternatives')
    def develop(view):
        k=view['inquiry']; assert view['evidence']['baseline_state']=='OBSERVED_FULL_CASE_SUPPORT'
        if k=='entitlement':
            return dict(concept='domain-conditioned organization',rival='general disposition',disposition='REVISE',reason='local evidence permits alternatives',measurement_question='What about property?',next_inquiry='property')
        if k=='property':
            assert view['concept_before']=='domain-conditioned organization'
            assert view['cohort_relations'][0]['state']=='SAME_ACTUAL_I03_COHORT__SAMPLE_DESCRIPTIVE_ONLY'
            advice=d.read_country_s04_decision_inquiry_selected(left,right,left_query_ref=lref,right_query_ref=rref,left_event_cell='1',right_event_cell='1',questions=(demand,),minimum_probabilities=(minimum,),discovery_authority=qa,authority_registry=qr,root_rule=qroot,child_rule=qchild,budget=1)
            decisions.append(advice)
            need=advice.inquiry_state=='FURTHER_AUTHORIZED_JOINT_REQUIRED'
            return dict(concept='cross-domain relation remains provisional',rival='independent domains',disposition='UNRESOLVED' if need else 'RETAIN',reason='research threshold '+advice.inquiry_state,measurement_question='Does entitlement travel with property?',next_inquiry='cross-domain' if need else None)
        assert view['concept_before']=='cross-domain relation remains provisional'
        cells=view['evidence']['baseline'];same=sum(x['raw_count'] for x in cells if x['output_states'][0]==x['output_states'][1])
        if revoke:original[-1][1].resolver.record=replace(original[-1][1].resolver.record,currentness='REVOKED')
        return dict(concept='aligned repertoire' if same==16 else 'contradictory repertoire',rival='opposite relation',disposition='RETAIN' if same==16 else 'FRACTURE',reason='actual observed joint, provisional interpretation',measurement_question='What material conditions reproduce this?',next_inquiry=None)
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')),patch.object(d,'execute_issued_workload',side_effect=AssertionError('new issuance')):
        with s:
            out=develop_social_concept(s,inquiries=menu,seed='entitlement',initial_concept='general disposition',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=budget,interpret=interpret,revise=revise,develop=develop)
    return out,s.stats(),decisions

@pytest.mark.parametrize('mode,concept',[(False,'aligned repertoire'),('OPPOSED','contradictory repertoire')])
def test_continuing_selected_concept(tmp_path,mode,concept):
    case=setup(tmp_path,mode)
    out,stats,advice=run(case,(CELLS[:1],CELLS),F(1,4))
    assert out['concept']==concept and [r['inquiry'] for r in out['records']]==['entitlement','property','cross-domain']
    assert [x['blobs_read'] for x in stats['selected_sources']]==[16,13]
    assert stats['retained_s04_reads']==3 and stats['original_native_i03_queries_executed']==0
    assert not out['semantic_truth_effect'] and not out['actor_v3_effect'] and out['pooled_joint'] is None
    assert len(advice)==1 and advice[0].observed_joint is None
    print(mode,concept,'FF selected reads', [x['blobs_read'] for x in stats['selected_sources']], 'B14 unary advice', [x['blobs_read'] for x in advice[0].selected_sources])

def test_sufficient_does_not_open_offered_root(tmp_path):
    case=setup(tmp_path);plan=case[2];bad=replace(plan[-1][1],expected_root='0'*64)
    out,stats,advice=run(case,(CELLS[:3],CELLS),F(1,2),plan=plan[:-1]+((plan[-1][0],bad),))
    assert [r['inquiry'] for r in out['records']]==['entitlement','property']
    assert out['unexamined']==[{'id':'cross-domain','state':'UNKNOWN_NOT_SELECTED'}]
    assert len(stats['selected_sources'])==1 and stats['retained_s04_reads']==2
    assert advice[0].inquiry_state=='MARGINAL_EVIDENCE_SUFFICIENT'
    print('sufficient:',stats['selected_sources'][0]['blobs_read'],'FF blobs; corrupt unselected offered root unopened')

def test_selected_guards_exact_predicate_and_repeat(tmp_path):
    e,menu,plan,*_=setup(tmp_path);s=session(plan);q=menu['entitlement']['question']
    with s:
        first=s.ask(q);blobs=s.stats()['selected_sources'][0]['blobs_read'];second=s.ask(q)
        assert first.original.receipt.ref==second.original.receipt.ref and s.stats()['selected_sources'][0]['blobs_read']==blobs
        with pytest.raises(ValueError,match='query/predicate identity mismatch'):
            s.ask(replace(q,predicate_ref=_ref('PREDICATE','foreign')))
        old=plan[0][1].resolver.record
        plan[0][1].resolver.record=replace(old,currentness='REVOKED')
        with pytest.raises(ValueError):s.ask(menu['cross-domain']['question'])
        with pytest.raises(ValueError):first.joint_workspace.query(S04Projection((),{}))
    print('same exact query reuses authenticated unit; wrong predicate and visited-root revocation refused')

def test_revocation_during_semantic_callback(tmp_path):
    case=setup(tmp_path)
    with pytest.raises(ValueError):run(case,(CELLS[:1],CELLS),F(1,4),revoke=True)

def test_selected_anchor_parity_and_foreign_root(tmp_path):
    e,menu,plan,*_=setup(tmp_path);s=session(plan);q=menu['entitlement']['question']
    with s:
        for index in (0,1,None,0):
            a=s.ask(replace(q,conditioner_index=index))
            full=e['cold'].read_s04(q.query_ref,conditioner_index=index)
            assert a.original.receipt.ref==full.first_consumer.receipt.ref
            assert a.original.knowledge.ref==full.first_consumer.knowledge.ref
            assert a.observation_scope.ref==full.observation_scope.ref
            assert s.stats()['selected_sources'][0]['blobs_read']==13
        assert len(s.stats()['selected_sources'][0]['selected_unit_hashes'])==1
    bad=replace(plan[-1][1],expected_root='0'*64)
    with session(plan[:-1]+((plan[-1][0],bad),)) as broken:
        with pytest.raises(ValueError):broken.ask(menu['cross-domain']['question'])
    with pytest.raises(ValueError):session(plan+(plan[0],))
    print('full/selected FF01 and observation refs agree at 3 anchor choices, 13 CAS; selected wrong root and duplicate exact route refused')
