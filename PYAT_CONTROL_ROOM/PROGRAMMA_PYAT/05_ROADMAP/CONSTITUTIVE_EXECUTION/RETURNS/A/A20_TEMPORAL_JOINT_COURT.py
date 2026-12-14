"""Actual generated I03/S04 joints, existing P07 gate, no original-wave claim."""
from dataclasses import replace
from fractions import Fraction
from itertools import product
from unittest.mock import patch
import pytest
import test_temporal_method_candidate as t
from rawlsing_next.tests import test_pre553_empirical_query as native
from rawlsing_next.tests.test_pre553_s04_general_joint_algebra import _ready
from rawlsing_next.pre553_empirical_objects import EmpiricalFact, canonicalize, semantic_hash
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_s04_observed_research import receive_s04_i03_research
from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace, S04GeneralAlgebraError
from rawlsing_next import pre553_empirical_query as kernel

C=t.CAND
F=Fraction

def frac(n,d=1):return canonicalize(F(n,d))

def scope(axes=(0,1,2),k=2,*,reverse=False,overlap=False,right_axes=None):
    l,la=t._time('a20-left',20 if reverse else 10)
    r,ra=t._time('a20-right',10 if reverse or overlap else 20)
    return dict(left_axes=axes,right_axes=axes if right_axes is None else right_axes,
        position_arity=k,left_time=l,right_time=r,population_ref=t.POP1),[la,ra]

def qualify(l,r,s,ts,*,skip=(),fail=(),equivalence=True):
    d=C.prepare_s04_temporal_joint(l,r,**s)
    ats=[];snapshots=list(ts)
    for surface in C.CANDIDATE_MINIMUM_SURFACES:
        if surface in skip:continue
        lr=t._surface_ref(d.left,surface);rr=t._surface_ref(d.right,surface)
        kind,op=t._SURFACE_DEFAULTS[surface]
        auth,snap=t._auth('A20-'+surface+'-'+d.governed_use_ref.content_hash[:16],kind,op,
            scope_refs=(lr,rr),target_use_value=d.governed_use_ref.as_dict())
        ats.append(C.ComparabilityAttestation(surface,lr,rr,auth,kind,op,
            'NOT_SATISFIED' if surface in fail else 'SATISFIED'))
        snapshots.append(snap)
    eq=None
    if equivalence and d.left.source_universe_ref!=d.right.source_universe_ref:
        eq,_=t._equivalence(d.left,d.right,target_use=d.governed_use_ref.object_id,
            tag='A20-'+d.governed_use_ref.content_hash[:16])
    p=C.TemporalComparabilityProfile(d.governed_use_ref,C.CANDIDATE_MINIMUM_SURFACES,tuple(ats),eq)
    return d,p,AuthorityRegistry(snapshots)

def compare(l,r,s,p,reg):
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('new I03')):
        out=C.compare_s04_temporal_joint(l,r,profile=p,registry=reg,**s)
    assert out['receipt_hash']==semantic_hash({k:v for k,v in out.items() if k!='receipt_hash'})
    return out

def from_counts(tag,counts,*,domains=None):
    rows=[]
    for (x,y),n in counts.items():
        for _ in range(n):rows.append({'id':f'R{len(rows)}','responses':{'X':x,'Y':y}})
    src=native._build_source(tag,rows,question_namespace='A20-SHARED-PROVISIONAL')
    if domains:src['target_domains']=domains
    qa=native._query_authority(tag);pred=native._branch_predicate(src,qa,tag='all')
    q=native._query(src,qa,pred,('X','Y'));e=native._run(src,qa,pred,q)
    assert e.facts[0].typed_state=='SUPPORTED'
    k=receive_s04_i03_research(query=q,execution=e)
    return S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref)

def test_same_margins_radically_changed_historical_configuration():
    l=_ready(parity=0,tag='A20-PARITY-L')[3];r=_ready(parity=1,tag='A20-PARITY-R')[3]
    s,ts=scope();d,p,reg=qualify(l,r,s,ts)
    o=compare(l,r,s,p,reg);m=o['movement']
    assert o['state']=='OBSERVED_RAW_JOINT_REDISTRIBUTION'
    assert m['joint_total_variation']==frac(1)
    assert m['position_total_variation']==m['repertoire_total_variation']==frac(0)
    assert all(a['conditional_total_variation']==frac(1) for a in m['positions'])
    assert all(a['delta']==a['common_support_within']==frac(0) for a in m['repertoire_margins'])
    assert compare(l,r,s,p,reg)==o
    assert m['individual_transition'] is m['intermediate_history'] is m['causal_attribution'] is None
    print('parity vs antiparity: joint TV=1, position and repertoire TV=0; each position conditional TV=1')

def test_exact_redistribution_and_separate_composition_from_within():
    l=from_counts('A20-MOVE-L',{(0,0):3,(0,1):1,(1,0):1,(1,1):3})
    r=from_counts('A20-MOVE-R',{(0,0):1,(0,1):1,(1,0):1,(1,1):5})
    s,ts=scope((0,1),1);_,p,reg=qualify(l,r,s,ts)
    m=compare(l,r,s,p,reg)['movement'];y=next(a for a in m['repertoire_margins'] if a['repertoire']==['1'])
    assert y['delta']==frac(1,4) and y['common_support_composition']==frac(5,48)
    assert y['common_support_within']==frac(7,48) and y['support_transition']==frac(0)
    print('repertoire 1: raw mass 1/2 -> 3/4; accounting composition 5/48 + within 7/48 = 1/4')

def test_entry_exit_observed_support_does_not_impute_conditionals():
    l=from_counts('A20-SUPPORT-L',{(0,0):2,(0,1):2})
    r=from_counts('A20-SUPPORT-R',{(1,0):1,(1,1):3})
    s,ts=scope((0,1),1);_,p,reg=qualify(l,r,s,ts)
    m=compare(l,r,s,p,reg)['movement']
    assert {x['state'] for x in m['positions']}=={'LEFT_ONLY_OBSERVED_SUPPORT','RIGHT_ONLY_OBSERVED_SUPPORT'}
    for x in m['positions']:
        assert x['conditional_total_variation'] is None
        for c in x['cells']:
            assert c['conditional_delta'] is c['common_support_within'] is c['common_support_composition'] is None
            assert c['left_conditional'] is None or c['right_conditional'] is None
    y=next(a for a in m['repertoire_margins'] if a['repertoire']==['1'])
    assert y['delta']==y['support_transition']==frac(1,4)
    print('zero position support: conditional remains unknown; direct support transition=1/4')

def test_equal_raw_proportions_different_counts_is_observed_no_change_only():
    l=from_counts('A20-ZERO-L',{(0,0):1,(1,1):1})
    r=from_counts('A20-ZERO-R',{(0,0):3,(1,1):3})
    s,ts=scope((0,1),1);_,p,reg=qualify(l,r,s,ts)
    o=compare(l,r,s,p,reg);m=o['movement']
    assert o['state']=='OBSERVED_RAW_JOINT_NO_CHANGE' and (m['left_n'],m['right_n'])==(2,6)
    assert m['joint_total_variation']==frac(0) and m['population_estimate'] is None

def test_refusal_cannot_turn_into_measured_zero():
    l=_ready(tag='A20-REFUSE-L')[3];r=_ready(tag='A20-REFUSE-R')[3]
    s,ts=scope()
    for kw in ({'skip':('construct_question_semantics',)},{'equivalence':False},{'fail':('response_surface_and_scale',)}):
        _,p,reg=qualify(l,r,s,ts,**kw);o=compare(l,r,s,p,reg)
        assert o['state']=='NONCOMPARABLE__NO_MOVEMENT' and o['movement'] is None
    _,p,reg=qualify(l,r,s,ts)
    reduced=replace(p,required_surfaces=p.required_surfaces[:-1],attestations=p.attestations[:-1])
    with pytest.raises(C.CandidateTemporalIntegrityError,match='eight'):compare(l,r,s,reduced,reg)
    with pytest.raises(C.CandidateTemporalIntegrityError,match='exact joint use'):compare(l,r,{**s,'position_arity':1},p,reg)
    with pytest.raises(C.CandidateTemporalIntegrityError,match='exact joint use'):compare(l,r,{**s,'right_time':replace(s['right_time'],start=21,end=21)},p,reg)
    with pytest.raises(C.CandidateTemporalIntegrityError,match='distinct observed'):C.prepare_s04_temporal_joint(l,l,**s)

def test_held_and_distinct_domains_remain_nonpositive():
    lq,le,_,l=_ready(tag='A20-HELD-L');rq,re,_,r=_ready(tag='A20-HELD-R')
    fact=re.facts[0]
    low=EmpiricalFact(typed_state='LOW_SUPPORT',authority_snapshot_refs=fact.authority_snapshot_refs,
        dependency_refs=fact.dependency_refs,producer_replay_locator_or_reference_root=fact.producer_replay_locator_or_reference_root,**dict(fact.semantic_fields))
    k=receive_s04_i03_research(query=rq,execution=replace(re,facts=(low,)))
    held=S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref)
    s,ts=scope();_,p,reg=qualify(l,held,s,ts)
    o=compare(l,held,s,p,reg);assert o['state']=='UPSTREAM_NONPOSITIVE__NO_MOVEMENT' and o['movement'] is None
    a=from_counts('A20-DOMAIN-L',{(0,0):1,(1,1):1})
    b=from_counts('A20-DOMAIN-R',{(0,0):1,(1,1):1},domains={'Y':('0','1','2')})
    s,ts=scope((0,1),1);_,p,reg=qualify(a,b,s,ts)
    o=compare(a,b,s,p,reg);assert o['state']=='DISTINCT_LITERAL_DOMAINS__NO_MOVEMENT' and o['movement'] is None

def test_same_or_reverse_time_does_not_authorize_forward_movement():
    l=_ready(tag='A20-ORDER-L')[3];r=_ready(parity=1,tag='A20-ORDER-R')[3]
    for kw in ({'reverse':True},{'overlap':True}):
        s,ts=scope(**kw);_,p,reg=qualify(l,r,s,ts)
        o=compare(l,r,s,p,reg);assert o['state']=='NO_STRICT_FORWARD_ORDER__NO_MOVEMENT' and o['movement'] is None

def test_source_guard_rechecked_and_wrong_source_use_refused():
    _,_,k,_=_ready(tag='A20-GUARD-L');_,_,kr,r=_ready(tag='A20-GUARD-R')
    state={'active':True,'calls':0}
    def guard():
        state['calls']+=1
        return state['active']
    l=S04GeneralJointWorkspace(knowledge=k,expected_knowledge_ref=k.ref,current_guard=guard)
    s,ts=scope();_,p,reg=qualify(l,r,s,ts)
    before=state['calls'];o=compare(l,r,s,p,reg)
    assert state['calls']-before>=4 and o['left_source']['source_current_check']=='BOUND_GUARD_PRE_POST__NOT_SOURCE_ISSUANCE'
    state['active']=False
    with pytest.raises(S04GeneralAlgebraError,match='CURRENT denied'):compare(l,r,s,p,reg)
    # Same old source-free scope cannot be substituted by another observation.
    other=_ready(tag='A20-GUARD-OTHER')[3];state['active']=True
    with pytest.raises(C.CandidateTemporalIntegrityError,match='exact joint use'):compare(l,other,s,p,reg)


def test_same_universe_different_facts_cannot_masquerade_as_waves():
    l=from_counts('A20-SAME-UNIVERSE',{(0,0):1,(1,1):1})
    r=from_counts('A20-SAME-UNIVERSE',{(0,1):1,(1,0):1})
    s,ts=scope((0,1),1)
    with pytest.raises(C.CandidateTemporalIntegrityError,match='distinct wave-local source universes'):
        C.prepare_s04_temporal_joint(l,r,**s)


def test_actual_cold_country_products_after_physical_source_deletion(tmp_path):
    """Two independently issued generated products, no new acquisition on use."""
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from rawlsing_next import pre553_saved_durable_delivery as delivery
    from rawlsing_next import pre553_durable_empirical_closure as closure
    from contextlib import ExitStack
    def create(label,mode):
        path=tmp_path/label;path.mkdir()
        e=acquire(path,mode);c,q,_=issue_followup(e)
        pin=(c._closure.root_path,dict(expected_root=c._closure.root_identity,
            expected_release_ref=c._closure.release_identities[0].release_ref,
            country_receipt=e['receipt'],workload=c._workload,resolver=c._resolver,
            host=c._host,purpose=c._purpose),q.ref)
        e['path'].unlink()
        return pin
    lp,lo,lq=create('l',False);rp,ro,rq=create('r','OPPOSED')
    s,ts=scope((0,1,2,3),2)
    with ExitStack() as stack:
        for owner,name in ((kernel,'execute_empirical_query'),(delivery,'execute_issued_workload'),
                           (delivery,'execute_publish_country')):
            stack.enter_context(patch.object(owner,name,side_effect=AssertionError('new source work '+name)))
        with patch.object(closure,'_load_blob',wraps=closure._load_blob) as blobs:
            l=delivery.open_country_product(lp,**lo).joint_workspace(lq)
            r=delivery.open_country_product(rp,**ro).joint_workspace(rq)
            reads=len(blobs.call_args_list)
            assert reads>0
            d,p,reg=qualify(l,r,s,ts)
            o=compare(l,r,s,p,reg);m=o['movement']
            assert compare(l,r,s,p,reg)==o
            assert len(blobs.call_args_list)==reads
        assert (m['left_n'],m['right_n'])==(16,16)
        assert m['joint_total_variation']==m['repertoire_total_variation']==frac(1)
        assert m['position_total_variation']==frac(0)
        assert all(a['conditional_total_variation']==frac(1) for a in m['positions'])
        assert all(o[side]['source_current_check']=='BOUND_GUARD_PRE_POST__NOT_SOURCE_ISSUANCE'
                   for side in ('left_source','right_source'))
        for i in (0,1):
            for val in ('0','1'):
                cells=[a for a in m['repertoire_margins'] if a['repertoire'][i]==val]
                assert sum(F(*a['left_mass']['$exact_fraction']) for a in cells)==F(1,2)
                assert sum(F(*a['right_mass']['$exact_fraction']) for a in cells)==F(1,2)
        lo['resolver'].record=replace(lo['resolver'].record,currentness='REVOKED')
        with pytest.raises(ValueError):compare(l,r,s,p,reg)
    print(f'cold country products: 16+16 cases, {reads} CAS load calls, no new CAS reads during temporal comparison/replay, no new I03, revoked warm reader refused')
