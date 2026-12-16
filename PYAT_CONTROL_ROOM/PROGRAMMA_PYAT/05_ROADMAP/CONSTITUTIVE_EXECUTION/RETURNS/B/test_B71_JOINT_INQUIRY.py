from fractions import Fraction as F
from test_B69_CONCLUSION_FEASIBILITY import fixture
from B71_JOINT_INQUIRY import Rival,Offer,plan


def run(n=5,**kw):
    f,frame,rows,axes,m=fixture(n)
    rs=(Rival('a',((0,'REPLICATE',None),)),Rival('b',((1,'REPLICATE',None),)))
    offers=(Offer('one',(None,),('a',),1,F(1)),Offer('all',(None,),('a',),n,F(3)))
    return plan(f,frame,rows,axes,m,kw.pop('rivals',rs),offers,eligible_n=n,**kw)


def test_measurement_guarantees_decision_not_predicted_answer():
    r=run(); assert [s for _,s,_,_ in r['baseline']]==['CONTINGENT','CONTINGENT']
    a,b=r['trials']; assert not a['guaranteed_decision'] and b['guaranteed_decision'] and b['guaranteed_unique']
    assert len(b['branches'])==6 and {x['necessary'] for x in b['branches']}=={('a',),('b',)}
    assert b['worst_unsettled']==0 and r['answer_trials']==8


def test_decision_not_unique_with_tie_or_overlapping_rivals():
    r=run(4); b=r['trials'][1]; assert b['guaranteed_decision'] and not b['guaranteed_unique']
    assert () in {x['necessary'] for x in b['branches']}
    r=run(rivals=(Rival('same1',((0,'REPLICATE',None),)),Rival('same2',((0,'REPLICATE',None),))))
    b=r['trials'][1]; assert b['guaranteed_decision'] and not b['guaranteed_unique']
    assert ('same1','same2') in {x['necessary'] for x in b['branches']}


def test_impossible_joint_rival_and_winner_claim():
    r=run(rivals=(Rival('contradiction',((0,'REPLICATE',None),(1,'REPLICATE',None))),Rival('full',((0,None,'FULL'),))))
    assert r['baseline'][0][1]=='IMPOSSIBLE' and r['baseline'][1][1]=='CONTINGENT'
    assert r['trials'][1]['guaranteed_decision']


def test_budget_never_guarantees_decision():
    r=run(query_cap=1); assert all(not t['guaranteed_decision'] for t in r['trials']) and r['query_trials']==1
    r=run(answer_cap=2,candidate_cap=2); assert len(r['trials'])==1 and r['held']==(('all','ANSWER_CAP',6),)
    r=run(candidate_cap=1); assert r['unvisited']==1
