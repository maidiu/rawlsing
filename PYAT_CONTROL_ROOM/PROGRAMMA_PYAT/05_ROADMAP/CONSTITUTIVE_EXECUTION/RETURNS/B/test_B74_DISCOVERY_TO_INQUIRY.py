from itertools import product
from fractions import Fraction as F
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B74_DISCOVERY_TO_INQUIRY import rivals,investigate


def h(c,e,d=1):
    return Hypothesis(c,e,('PARTITION',(('A',),),()),F(4,5),F(1,2),d,10,8,3,3)


def test_rival_grammar_context_fracture_and_quotient():
    f=Frozen('source','digest',(('A',(0,1)),('K',(0,1))),tuple(h((('K',k),),(('A',1),)) for k in (0,1)))
    r=rivals(f,budget=100)
    assert r['unvisited']==0 and r['visited']==27
    assert len({x.claims for x in r['rivals']})==len(r['rivals'])
    assert any(x.claims==((0,'REPLICATE',None),(1,'REVERSE',None)) for x in r['rivals'])
    assert any(len(a)>1 for _,a in r['aliases'])
    assert rivals(f,budget=2)['unvisited']==25
    assert rivals(f,hypothesis_cap=1)['status']=='HELD'


def run(flip=0,partial=False):
    training=dict(frame='train',rows=[((a,b,a^b,k),10) for a,b,k in product(range(2),range(2),range(4))],axes=('A','B','C','K'),targets=('A','B','C'),features=(),blocks=('K',),domains={**{a:range(2) for a in 'ABC'},'K':range(4)})
    discovery=dict(event_order=3,event_budget=20,nominations=8,order=0,scope_budget=0,partition_budget=3,forest_budget=3,limit=4)
    rows=[((a,b,None if partial and a==b==0 else a^b^flip),1) for a,b in product(range(2),repeat=2)]
    target=dict(frame='target',rows=rows,axes=('a','b','c'),mapping={a:(a.lower(),((0,0),(1,1))) for a in 'ABC'},eligible_n=4)
    return investigate(training,target,discovery_options=discovery,rival_options={'budget':100},inquiry_options=dict(field_costs={a:F(1) for a in 'abc'},sizes=(1,),max_order=1,depth=1))


def test_training_frozen_across_adverse_target_and_rivals():
    a=run(); b=run(1)
    assert a['frozen']==b['frozen'] and a['rivals']==b['rivals']
    x=dict(a['inquiry']['root']['classification']); y=dict(b['inquiry']['root']['classification'])
    assert x['global:replication']=='NECESSARY' and y['global:replication']=='IMPOSSIBLE'
    assert x['global:reversal']=='IMPOSSIBLE' and y['global:reversal']=='NECESSARY'
    assert a['inquiry']['root']['status']==b['inquiry']['root']['status']=='STOP'


def test_partial_target_originates_query_and_all_answer_decision():
    a=run(partial=True); p=a['inquiry']['root']
    assert p['guaranteed'] and p['status']=='PROVED_POLICY' and p['worst_cost']==1
    assert p['selected']['offer'].axes==('c',)
    assert len(p['selected']['branches'])==2
    assert all(v['status']=='STOP' for _,v in p['selected']['branches'])
