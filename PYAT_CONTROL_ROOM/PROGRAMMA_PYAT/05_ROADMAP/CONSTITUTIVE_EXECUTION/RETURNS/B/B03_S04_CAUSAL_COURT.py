"""Independent B court against exact R5 inherited sourcefree I03/S04 owners.
Run from authenticated source tree: PYTHONPATH=. python -m pytest -q PATH.
Generated respondents are test material, never survey evidence.
"""
from collections import Counter
from itertools import combinations, product
from fractions import Fraction
import pytest
from rawlsing_next.tests import test_pre553_empirical_query as native
from rawlsing_next.pre553_s04_observed_research import (
    receive_s04_i03_research, receive_s04_observation_scope,
    compare_s04_observation_scopes,
)
from rawlsing_next.pre553_s04_general_joint_algebra import (
    S04GeneralJointWorkspace, S04Projection, S04GeneralAlgebraError,
)

AXES = ('X','Y','Z')

def rows_from_counts(counts):
    return [{'id': f'R{j:03d}', 'responses': dict(zip(AXES, cell))}
            for j, cell in enumerate(cell for cell,n in counts.items() for _ in range(n))]

def inputs(tag, rows, **kwargs):
    source = native._build_source(tag, rows, **kwargs)
    auth = native._query_authority(tag)
    return source, auth

def receive(source, auth, targets=AXES, risk='R', members=None, **kwargs):
    pred = native._branch_predicate(source, auth, members=members)
    query = native._query(source, auth, pred, targets, risk=risk, **kwargs)
    execution = native._run(source, auth, pred, query)
    k = receive_s04_i03_research(query=query, execution=execution)
    return query, execution, k

def workspace(k, **kwargs):
    return S04GeneralJointWorkspace(knowledge=k, expected_knowledge_ref=k.ref, **kwargs)

def read(w, axes, conditions):
    return w.query(S04Projection(tuple(axes), conditions)).material()

def actual_counts(p):
    return {tuple(c['output_states']):c['raw_count'] for c in p['complete_output_cells']}

def oracle(rows, axes, conditions):
    selected = [row for row in rows if all(str(row['responses'][AXES[i]]) == s for i,s in conditions.items())]
    c = Counter(tuple(str(row['responses'][AXES[i]]) for i in axes) for row in selected)
    return len(selected), {v:c[v] for v in product(('0','1'),repeat=len(axes))}

def probability(w, axes, conditions, output):
    p=read(w,axes,conditions)
    return Fraction(actual_counts(p)[tuple(output)],p['raw_selected_full_case_n'])

def test_simpson_reversal_and_direction_are_descriptive_not_causal():
    # Exposure Y has a positive association with Z inside each X stratum,
    # but a negative aggregate association due to unequal composition.
    rows=rows_from_counts({(0,1,1):2,(0,1,0):8,(0,0,0):2,
                           (1,1,1):2,(1,0,1):8,(1,0,0):2})
    source,auth=inputs('B03-SIMPSON',rows)
    _,_,k=receive(source,auth)
    w=workspace(k)
    for axes in [(0,1,2),(1,2),(2,),(1,),()]:
        for cond in ({},{0:'0'},{0:'1'},{1:'1'},{2:'0'},{0:'1',1:'0'}):
            if set(axes)&set(cond): continue
            p=read(w,axes,cond)
            n,c=oracle(rows,axes,cond)
            assert p['raw_selected_full_case_n']==n and actual_counts(p)==c
            assert p['population_variance_or_causal_estimate'] is None
            assert p['comparative_predictor_rank'] is None
    assert probability(w,(2,),{1:'1'},('1',))==Fraction(1,3)
    assert probability(w,(2,),{1:'0'},('1',))==Fraction(2,3)
    assert probability(w,(2,),{0:'0',1:'1'},('1',))==Fraction(1,5)
    assert probability(w,(2,),{0:'0',1:'0'},('1',))==0
    assert probability(w,(2,),{0:'1',1:'1'},('1',))==1
    assert probability(w,(2,),{0:'1',1:'0'},('1',))==Fraction(4,5)
    assert probability(w,(1,),{0:'0',2:'0'},('1',))==Fraction(4,5)
    assert probability(w,(2,),{0:'0',1:'1'},('0',))==Fraction(4,5)
    assert probability(w,(1,),{0:'0',2:'1'},('1',))==1 # not the forward 1/5


def test_parity_pair_projection_equivalence_does_not_entail_triple_equivalence():
    ws=[]
    for parity in (0,1):
        rows=rows_from_counts({(x,y,x^y^parity):1 for x,y in product((0,1),repeat=2)})
        source,auth=inputs(f'B03-PARITY-{parity}',rows)
        _,_,k=receive(source,auth)
        w=workspace(k)
        ws.append(w)
        assert actual_counts(read(w,(0,1,2),{}))==oracle(rows,(0,1,2),{})[1]
    for size in (1,2):
        for axes in combinations(range(3),size):
            assert actual_counts(read(ws[0],axes,{}))==actual_counts(read(ws[1],axes,{}))
    assert probability(ws[0],(2,),{0:'1',1:'1'},('1',))==0
    assert probability(ws[1],(2,),{0:'1',1:'1'},('1',))==1
    assert read(ws[0],(),{0:'1',1:'1',2:'1'})['state']=='ZERO_WITHIN_RESOLVED_FULL_CASES'


def test_same_size_risk_sets_are_not_same_observation_cohort():
    rows=rows_from_counts({(0,0,0):2,(1,1,1):2})
    r,s={x['id'] for x in rows[:2]},{x['id'] for x in rows[2:]}
    source,auth=inputs('B03-RISK',rows,risk_sets={'R':{a:r for a in AXES},'S':{a:s for a in AXES}})
    scopes=[]
    for risk in ('R','S'):
        q,e,k=receive(source,auth,risk=risk,tag=risk)
        scope=receive_s04_observation_scope(query=q,execution=e,knowledge=k)
        assert scope.material()['i03_known_true_condition_n']==2
        assert scope.material()['observed_route_and_nonresponse_cause'] is None
        scopes.append(scope)
    p=compare_s04_observation_scopes(*scopes).material()
    assert p['state']=='DIFFERENT_ACTUAL_RESPONDENT_COHORTS__NO_NAIVE_RATE_COMPARISON'
    assert p['identical_known_true_respondent_set'] is False
    assert p['scientific_estimator_or_causal_comparison'] is None


def test_unknown_routing_does_not_certify_zero_or_silence():
    rows=rows_from_counts({(0,0,0):1,(1,1,1):1})
    r={rows[0]['id']}
    source,auth=inputs('B03-UNKNOWN-ROUTE',rows,risk_sets={'R':{a:r for a in AXES}},nonmember_routing_state='ROUTING_UNKNOWN')
    q,e,k=receive(source,auth)
    sc=receive_s04_observation_scope(query=q,execution=e,knowledge=k).material()
    p=read(workspace(k),(2,),{0:'1'})
    assert k.material()['state']=='PRODUCER_TYPED_HELD'
    assert p['state']=='UPSTREAM_SCIENCE_OR_SOURCE_HELD'
    assert p['raw_selected_full_case_n'] is None and p['complete_output_cells']==[]
    assert sc['verified_eligible_member_set_sha256'] is None
    assert sc['observed_route_and_nonresponse_cause'] is None


def test_currentness_revocation_does_not_serve_cached_projection():
    rows=rows_from_counts({(0,0,0):1,(1,1,1):1})
    source,auth=inputs('B03-REVOKE',rows)
    _,_,k=receive(source,auth)
    current=[True]
    w=workspace(k,current_guard=lambda:current[0])
    assert read(w,(2,),{0:'1'})['raw_selected_full_case_n']==1
    current[0]=False
    with pytest.raises(S04GeneralAlgebraError,match='CURRENT denied'):
        read(w,(2,),{0:'1'})


def test_explicit_nonanswer_events_are_not_imputed_absence():
    rows=[{'id':str(i),'responses':{'Z':v}} for i,v in enumerate([0,1,98,99,97])]
    source,auth=inputs('B03-NONANSWER',rows,event_states={('2','Z'):'DK',('3','Z'):'REFUSAL',('4','Z'):'MISSING'})
    q,e,k=receive(source,auth,targets=('Z',),asked_eligible_raw=True)
    summary=receive_s04_observation_scope(query=q,execution=e,knowledge=k).material()['source_asked_eligible_raw_summary']
    assert summary['asked_eligible_n']==5 and summary['substantive_response_n']==2
    assert summary['population_inference'] is None
    p=read(workspace(k),(0,),{})
    from rawlsing_next.pre553_empirical_objects import canonical_json
    counts={canonical_json(c['output_states'][0]):c['raw_count'] for c in p['complete_output_cells']}
    for state in ('DK','REFUSAL','MISSING'):
        assert counts[canonical_json({'typed_response_state':state})]==1
    assert p['raw_selected_full_case_n']==5
    # Eligibility exists but the actual event is absent, not source-typed missing.
    rows[-1]['responses']={}
    source,auth=inputs('B03-NO-EVENT',rows,event_states={('2','Z'):'DK',('3','Z'):'REFUSAL'})
    q,e,k=receive(source,auth,targets=('Z',),asked_eligible_raw=True)
    summary=receive_s04_observation_scope(query=q,execution=e,knowledge=k).material()['source_asked_eligible_raw_summary']
    assert summary['state']=='UPSTREAM_HELD__NO_COMPLETE_DISTRIBUTION'
    assert summary['asked_eligible_n'] is None
    assert read(workspace(k),(0,),{})['state']=='UPSTREAM_SCIENCE_OR_SOURCE_HELD'
