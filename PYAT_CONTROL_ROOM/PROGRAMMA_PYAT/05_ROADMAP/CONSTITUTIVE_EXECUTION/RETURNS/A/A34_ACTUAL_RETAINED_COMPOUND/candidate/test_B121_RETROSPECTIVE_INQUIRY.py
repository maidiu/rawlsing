from fractions import Fraction as F
from dataclasses import replace
from itertools import product
import pytest
from B121_RETROSPECTIVE_INQUIRY import experiment,mask,reveal,visible
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train,AX
from test_B115_HYBRID_QUANTITATIVE_COURT import huge
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval


def ready(flip=False):
    g,a,b=setup();f=train(g,a,b)['frozen'];a,b=setup(flip)[1:];roles=('C','X','Y')
    return (f,('v0','v1'),a,b,AX),dict(left_n=32,right_n=32,field_costs={x:F(1) for x in roles},sizes=(1,),max_order=1,depth=2,withholding=((),(((0,0,int(flip)),('Y',),2),)))


def test_retrospective_support_and_adverse_reveal_conserved():
    for flip in (False,True):
        a,k=ready(flip);q=experiment(*a,**k)
        assert q['status']=='SETTLED' and q['state']['labels']==q['truth'] and len(q['history'])<=2
        assert sum(n for _,n in q['masked'][1])==32
        assert all(s==('IMPOSSIBLE' if flip else 'NECESSARY') for name,s in q['truth'] if name.endswith(':inside'))
        assert q['state']['spent_cost']<=2


def test_failed_simulated_response_spends_right_without_changing_truth():
    a,k=ready();q=experiment(*a,**k,success_counts=(0,))
    assert q['status']=='RESPONSE_PREMISE_BREACH' and not q['state']['guaranteed'] and q['state']['spent_cost']==1
    assert q['unrevealed'][1]==2
    assert any(tag==('Y',) and row[-1] is None and n==1 for (row,tag),n in q['state']['attempt_groups'][1])
    with pytest.raises(ValueError):experiment(*a,**k,success_counts=(2,))


def test_large_count_zero_cost_and_invalid_withholding():
    a,k=huge();f,n,_,_,roles=a;N=10**12
    l=[((0,0,0),N+1),((0,1,0),1)];r=[((0,0,0),1),((0,1,1),N+1)]
    q=experiment(f,n,l,r,roles,**k,withholding=((((0,0,0),('C',),N),),(((0,1,1),('C',),N),)))
    assert q['status']=='SETTLED' and q['state']['spent_cost']==0 and q['unrevealed']==(N,N)
    for w in ((((0,0,0),('C',),N+2),),(((0,0,0),('C',),N),((0,0,0),('Y',),2))):
        with pytest.raises(ValueError):experiment(f,n,l,r,roles,**k,withholding=(w,()))

def test_exact_actual_retained_retrospective_inquiry(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from B85_RETAINED_CONTEXT_TRANSFER import Request,Correspondence,align
    from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
    from B89_REFINEMENT_RIVALS import compile
    from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands
    from B121_RETROSPECTIVE_INQUIRY import receive
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    a,_,c=sources(tmp_path);s,p,dom=a;t,q,_=c;roles=('X','Y','P');l=s._scientific_panel(p.axes);r=t._scientific_panel(q.axes)
    x=Correspondence(l[0],r[0],tuple((k,k,tuple((v,v) for v in dom[k])) for k in roles),'test-only correspondence');req=Request(t,q.axes,x)
    g=compile(FrozenLaw(('model0','model1'),'generated-premise',('X',),'Y','P',tuple((k,dom[k]) for k in roles),(dom['Y'][1],),(dom['P'][1],),(LocalClaim((dom['X'][0],),'NEGATIVE',Interval(F(-2),F(-2)),()),),F(),()),())['grammar']
    f=FrozenBands(g,('cal0','cal1'),'generated-band',(F(-2),F(0),F(2)),(Band(((0,F(1)),),Interval(F(-2),F(0)),()),))
    rows,_=align(r[1],q.axes,roles,dict(g.domains),x);row,n=rows[0]
    def run():return receive(s,p.axes,l[0],req,f,withholding=((),((row,('P',),1),)),field_costs={k:F(1) for k in roles},sizes=(1,),max_order=1,depth=1)
    v=run();assert v['status']=='SETTLED' and v['observed_n']==(16,16) and v['truth']==v['state']['labels']
    assert s.calls==t.calls==0 and v['state']['spent_cost']<=1
    resolver=t.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):run()
