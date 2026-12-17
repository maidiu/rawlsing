from dataclasses import replace
from copy import deepcopy
import json
from itertools import product
import random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold
from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry
from B169_TEMPORAL_MECHANISMS import Cut,Binding,TemporalInquiry,abduct,verify,compile_packet,_kernel,_histories,solicit
from test_B156_OBSERVATION_CONTINUATION import wire


def fixture():
    s=Source('production account','1','ledger://fixture','pin','generated archive');subject=Entity('worksite','mill')
    cuts=tuple(Cut('t'+str(i),str(1842+i),'independently ordered cut') for i in range(3))
    lenses=tuple(Lens(s,subject,'stock',(),c.at,'sacks','MEASURED','qualified gross stock') for c in cuts)
    operands=tuple(Operand('stock'+str(i),'Recorded material stock',(l,),True,'functional dated reading') for i,l in enumerate(lenses))
    q=Inquiry('Does feedback reproduce material stock?',operands,'bounded generated inquiry')
    probes=tuple(Probe('p'+str(i),'Dated stock proposition',canonical(['eq',a.name,v]),'qualified probe') for i,(a,v) in enumerate(zip(operands,(1,2,3))))
    structural=StructuralInquiry(q,probes,'independent structural inquiry')
    bindings=tuple(Binding(p.name,c.key,'exact date correspondence') for p,c in zip(probes,cuts))
    t=TemporalInquiry(structural,cuts,bindings,'independent ordered temporal scope')
    rows=tuple(Bundle('dated record',s,(observe('stock',subject,v,s,'p'+str(i),at=cuts[i].at,unit='sacks',mode='MEASURED'),)) for i,v in ((0,1),(2,3)))
    f=EvidenceFabric.empty()
    for b in rows:f=f.admit(b)
    ad=(s,*cuts,*lenses,*operands,q,*probes,structural,*bindings,t,*rows)
    states=[dict(name='stock',meaning='hypothetical stock',domain=[0,1,2,3],initial=[1]),dict(name='control',meaning='hypothetical reproduction capacity',domain=[False,True],initial=[False,True])]
    rise=['map',['state','stock'],[[0,1],[1,2],[2,3],[3,3]]]
    authority=['map',['state','stock'],[[0,False],[1,True],[2,True],[3,True]]]
    outputs={p.name:['eq',['state','stock'],['const',v]] for p,v in zip(probes,(1,2,3))}
    model=lambda name,updates:dict(name=name,account='finite conjecture',parameters=[],drivers=[],states=deepcopy(states),updates=updates,outputs=deepcopy(outputs))
    packet=dict(reason='Material feedback versus stagnation',rivals=[model('feedback',{'stock':['if',['state','control'],rise,['state','stock']],'control':authority}),model('stagnation',{'stock':['state','stock'],'control':authority})])
    return t,f,ad,packet,rows


def test_actual_u01_lagged_feedback_and_dated_constraints():
    q,f,ad,p,rows=fixture();r=abduct(q,f,p,admitted=ad);a,b=map(json.loads,r.candidates)
    assert dict(r.probe_labels)=={'p0':'SUPPORTED_ONLY','p1':'UNRESOLVED','p2':'SUPPORTED_ONLY'}
    assert a['compatible']==1 and b['compatible']==0
    assert a['histories']==b['histories']==2
    vector,count,witness=a['joint_predictions'][0]
    assert dict(vector)=={'p0':True,'p1':True,'p2':True} and count==1
    assert [json.loads(dict(s)['stock']) for s in witness[1]]==[1,2,3]
    assert verify(r,f,admitted=ad)==r
    new=abduct(q,f.revoke(rows[1].id),p,admitted=ad)
    assert [json.loads(c)['compatible'] for c in new.candidates]==[2,2]
    assert new.packet==r.packet
    with pytest.raises(ScienceHold):verify(r,f.revoke(rows[1].id),admitted=ad)


def test_temporal_probe_scope_no_implicit_date_transport():
    q,f,ad,p,rows=fixture()
    for x in (q,q.cuts[0],q.bindings[0],q.structural,rows[0]):
        with pytest.raises(ScienceHold):abduct(q,f,p,admitted=tuple(y for y in ad if y!=x))
    b=replace(q.bindings[0],cut='t1');bad=replace(q,bindings=(b,*q.bindings[1:]))
    with pytest.raises(ScienceHold,match='cross-date'):abduct(bad,f,p,admitted=(*ad,b,bad))
    with pytest.raises(ScienceHold,match='history budget'):abduct(q,f,p,admitted=ad,path_cap=3)


def test_total_tables_and_finite_type_safety():
    q,f,ad,p,_=fixture()
    for expr in (['map',['state','stock'],[[0,1],[1,2]]],['const',4],['if',['state','stock'],['const',1],['const',2]],['driver','invented']):
        x=deepcopy(p);x['rivals'][0]['updates']['stock']=expr
        with pytest.raises(ScienceHold):abduct(q,f,x,admitted=ad)
    x=deepcopy(p);x['rivals'][0]['outputs']['p0']=['state','stock']
    with pytest.raises(ScienceHold,match='Boolean'):abduct(q,f,x,admitted=ad)
    # Boolean true and numeric one are distinct canonical values.
    x=deepcopy(p);x['rivals'][0]['states'][0]['domain']=[0,1,2,3,True]
    with pytest.raises(ScienceHold,match='total'):abduct(q,f,x,admitted=ad)


def test_persistent_parameters_varying_drives_and_joint_path_witnesses():
    q,f,ad,p,_=fixture()
    m=p['rivals'][0]
    m['parameters']=[dict(name='rule',meaning='persistent rule',domain=[False,True])]
    m['drivers']=[dict(name='pressure',meaning='changing external pressure',domain=[False,True])]
    m['updates']['control']=['and',['parameter','rule'],['driver','pressure']]
    model=compile_packet(p,('p0','p1','p2'))[0]
    paths=tuple(_histories(model,3));assert len(paths)==16
    assert {tuple(dict(d)['pressure'] for d in ds) for _,_,ds in paths}==set(product(('false','true'),repeat=2))
    for parameters,states,drives in paths:
        rule=dict(parameters)['rule']
        assert [dict(s)['control'] for s in states[1:]]==['true' if rule==dict(d)['pressure']=='true' else 'false' for d in drives]
    r=abduct(q,f,p,admitted=ad);c=json.loads(r.candidates[0])
    assert c['compatible']==2 and sum(x[1] for x in c['joint_predictions'])==2


def test_100_random_simultaneous_feedback_tables_match_independent_oracle():
    rng=random.Random(169)
    for _ in range(100):
        tables=tuple(tuple(rng.randrange(3) for _ in range(3)) for _ in range(2))
        def make(n,t):
            return dict(name=n,account='model',parameters=[],drivers=[],states=[dict(name='x',meaning='state',domain=[0,1,2],initial=[0,1,2])],updates={'x':['map',['state','x'],[[i,v] for i,v in enumerate(t)]]},outputs={'first':['eq',['state','x'],['const',1]],'last':['eq',['state','x'],['const',2]]})
        p=dict(reason='test',rivals=[make(n,t) for n,t in zip(('a','b'),tables)])
        ms=compile_packet(p,('first','last'));labels={'first':'SUPPORTED_ONLY','last':'UNRESOLVED'}
        result=tuple(map(json.loads,_kernel(ms,(0,1,2),{'first':0,'last':2},labels,100)))
        for c,t in zip(result,tables):
            assert c['compatible']==1 and c['histories']==3
            assert dict(c['joint_predictions'][0][0])=={'first':True,'last':t[t[1]]==2}


def test_model_solicitation_actual_owner_with_controlled_callback_wire(wire):
    q,f,ad,p,_=fixture();calls=[]
    def propose(raw):calls.append(json.loads(raw));return json.dumps(p)
    r,prompt,raw,receipt=solicit(q,f,propose,admitted=ad)
    assert calls[0]['probe_cuts']=={'p0':0,'p1':1,'p2':2}
    assert r.packet==canonical(json.loads(raw)) and json.loads(receipt)['empirical_authority'] is False
    assert verify(r,f,admitted=ad)==r
