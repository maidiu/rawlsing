from fractions import Fraction as F
from test_B69_CONCLUSION_FEASIBILITY import fixture
from B71_JOINT_INQUIRY import Rival
from B73_ADAPTIVE_JOINT_POLICY import policy


def run(n=3,**kw):
    f,t,r,a,m=fixture(n)
    rivals=kw.pop('rivals',(Rival('a',((0,'REPLICATE',None),)),Rival('b',((1,'REPLICATE',None),))))
    opts=dict(eligible_n=n,field_costs={'a':F(1)},sizes=(1,),max_order=1,depth=3)
    opts.update(kw)
    return policy(f,t,r,a,m,rivals,**opts)


def test_adaptive_majority_early_stop_and_worst_case():
    r=run(); p=r['root']; assert p['guaranteed'] and p['exhaustive']
    assert p['best_cost']==2 and p['worst_cost']==3
    for _,b in p['selected']['branches']:
        assert b['status']=='PROVED_POLICY'
        assert sorted(c['status'] for _,c in b['selected']['branches'])==['PROVED_POLICY','STOP']


def test_decision_not_unique_even_when_settled():
    r=run(2,goal='UNIQUE',depth=2)['root']; assert not r['guaranteed'] and r['exhaustive']
    assert run(2,goal='DECISION',depth=2)['root']['guaranteed']


def test_budget_and_cost_holds_distinguished():
    r=run(node_cap=1)['root']; assert not r['guaranteed'] and not r['exhaustive']
    r=run(answer_cap=1)['root']; assert not r['guaranteed'] and r['blocked'][0][1]=='ANSWER_CAP'
    r=run(cost_cap=F(2))['root']; assert not r['guaranteed'] and r['exhaustive']
    r=run(query_cap=1)['root']; assert not r['guaranteed'] and r['reason']=='QUERY_CAP'


def test_short_horizon_and_full_measurement():
    assert not run(depth=1)['root']['guaranteed']
    r=run(depth=1,sizes=('ALL',))['root']; assert r['guaranteed'] and r['worst_cost']==3


def test_already_impossible_rival_needs_no_measurement():
    r=run(rivals=(Rival('contradiction',((0,'REPLICATE',None),(1,'REPLICATE',None))),))
    assert r['root']['status']=='STOP' and r['answer_trials']==0 and r['root']['necessary']==()
