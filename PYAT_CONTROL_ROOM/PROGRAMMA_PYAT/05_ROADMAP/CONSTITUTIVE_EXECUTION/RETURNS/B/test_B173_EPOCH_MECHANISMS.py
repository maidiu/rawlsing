from copy import deepcopy
from dataclasses import replace
import json,random
import pytest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B170_TEMPORAL_QUOTIENT import Limits
from B173_EPOCH_MECHANISMS import Epoch,EpochInquiry,abduct,verify
from test_B169_TEMPORAL_MECHANISMS import fixture


def example():
    t,f,ad,p,rows=fixture();a=Epoch('old',('t0','t1'),'ordered old organization');b=Epoch('new',('t2',),'ordered new organization')
    q=EpochInquiry(t,(a,b),'explicit hypothetical epoch division');old=deepcopy(p['rivals']);new=[];bridges=[]
    for m in old:
        del m['outputs']['p2'];name=m['name']
        new.append(dict(name=name,account='reconstituted organization',parameters=[dict(name='owner',meaning='new authority form',domain=['public','private'])],drivers=[],states=[dict(name='reserve',meaning='new qualitative stock',domain=['scarce','ample'],initial=['scarce','ample'])],updates={'reserve':['state','reserve']},outputs={'p2':['eq',['state','reserve'],['const','ample']]}))
        bridges.append(dict(name=name,account='explicit change',drivers=[],parameters={'owner':['map',['state','control'],[[False,'private'],[True,'public']]]},states={'reserve':['map',['state','stock'],[[0,'scarce'],[1,'scarce'],[2,'ample'],[3,'ample']]]}))
    return q,f,(*ad,a,b,q),dict(reason=p['reason'],epochs=[dict(key='old',rivals=old),dict(key='new',rivals=new)],bridges=[{'from':'old','to':'new','rivals':bridges}]),rows


def test_actual_owner_changed_organization_and_exact_witness():
    q,f,ad,p,rows=example();r=abduct(q,f,p,admitted=ad);a,b=map(json.loads,r.candidates)
    assert (a['compatible'],b['compatible'])==(1,0)
    v,n,w=a['joint_predictions'][0];assert dict(v)=={'p0':True,'p1':True,'p2':True} and n==1
    assert dict(w[-1][1])=={'owner':'"public"'} and dict(w[-1][2])=={'reserve':'"ample"'}
    assert dict(w[-2][2])['stock']=='2' and len(w)==3
    assert verify(r,f,admitted=ad)==r
    assert [json.loads(c)['compatible'] for c in abduct(q,f.revoke(rows[1].id),p,admitted=ad).candidates]==[2,2]


def test_no_implicit_copy_or_unsupported_epoch_scope():
    q,f,ad,p,_=example()
    for x in (q,q.epochs[0],q.temporal):
        with pytest.raises(ScienceHold):abduct(q,f,p,admitted=tuple(y for y in ad if y!=x))
    bad=replace(q,epochs=q.epochs[::-1])
    with pytest.raises(ScienceHold,match='partition'):abduct(bad,f,p,admitted=(*ad,bad))
    for expr in (None,['state','reserve'],['const','invalid']):
        z=deepcopy(p);s=z['bridges'][0]['rivals'][0]['states']
        if expr is None:del s['reserve']
        else:s['reserve']=expr
        with pytest.raises(ScienceHold):abduct(q,f,z,admitted=ad)
    with pytest.raises(ScienceHold):abduct(q,f,p,admitted=ad,limits=Limits(work_cap=1))


def test_boundary_drives_and_prefix_survive_retirement():
    q,f,ad,p,_=example()
    for b in p['bridges'][0]['rivals']:
        b['drivers']=[dict(name='shock',meaning='variable boundary pressure',domain=[False,True])]
        b['states']['reserve']=['map',['driver','shock'],[[False,'scarce'],[True,'ample']]]
    r=abduct(q,f,p,admitted=ad);a,b=map(json.loads,r.candidates)
    assert (a['histories'],a['compatible'],b['histories'],b['compatible'])==(4,2,4,2)
    assert len(a['joint_predictions'])==2
    assert {dict(v)['p1'] for v,_,_ in a['joint_predictions']}=={False,True}
    assert len(b['joint_predictions'])==1 and b['joint_predictions'][0][1]==2


def test_100_random_boundary_tables_match_independent_counts():
    rng=random.Random(173)
    for _ in range(100):
        q,f,ad,p,_=example();tables=[]
        for b in p['bridges'][0]['rivals']:
            table=[rng.choice(['scarce','ample']) for _ in range(4)];tables.append(table)
            b['states']['reserve']=['map',['state','stock'],[[i,v] for i,v in enumerate(table)]]
        r=abduct(q,f,p,admitted=ad)
        a,b=map(json.loads,r.candidates)
        assert a['compatible']==sum(tables[0][x]=='ample' for x in (1,2))
        assert b['compatible']==2*(tables[1][1]=='ample')
