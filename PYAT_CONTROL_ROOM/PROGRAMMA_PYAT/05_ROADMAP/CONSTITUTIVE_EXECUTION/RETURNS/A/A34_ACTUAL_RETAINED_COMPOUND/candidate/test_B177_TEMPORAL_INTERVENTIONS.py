from dataclasses import replace
import json,random
import pytest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B170_TEMPORAL_QUOTIENT import abduct
from B173_EPOCH_MECHANISMS import abduct as epoch_abduct
from B177_TEMPORAL_INTERVENTIONS import Action,Intervention,Design,assess,verify
from test_B169_TEMPORAL_MECHANISMS import fixture
from test_B173_EPOCH_MECHANISMS import example


def design(r,cut,target,name,value):
    actions=tuple(Action(n,name,json.dumps(value,separators=(',',':')),'qualified rival variable') for n in ('feedback','stagnation'))
    i=Intervention(cut,target,actions,'hypothetical override');d=Design(r.identity,(i,),'independent paired experiment')
    return d,(*actions,i,d)


def test_paired_actual_history_support_not_product_of_marginals():
    q,f,ad,p,rows=fixture();r=abduct(q,f,p,admitted=ad);d,extra=design(r,'t0','state','control',False)
    out=assess(r,f,d,admitted=(*ad,*extra));a,b=map(json.loads,out.candidates)
    assert (a['histories'],a['baseline_compatible'],b['baseline_compatible'])==(2,1,0)
    assert dict(a['effects'])['p2']==[[True,False,1]] and not b['paired_predictions']
    base,alt,n,w=a['paired_predictions'][0]
    assert dict(base)=={'p0':True,'p1':True,'p2':True} and dict(alt)=={'p0':True,'p1':False,'p2':False}
    assert dict(w[0][1])['control']=='true' and dict(w[0][3])['control']=='false'
    assert verify(out,f,admitted=(*ad,*extra))==out
    for x in extra:
        with pytest.raises(ScienceHold):assess(r,f,d,admitted=tuple(y for y in (*ad,*extra) if y!=x))


def test_epoch_intervention_only_at_current_variable_inventory():
    q,f,ad,p,_=example();r=epoch_abduct(q,f,p,admitted=ad);d,extra=design(r,'t2','state','reserve','scarce')
    a,b=map(json.loads,assess(r,f,d,admitted=(*ad,*extra)).candidates)
    assert dict(a['effects'])['p2']==[[True,False,1]] and dict(a['effects'])['p1']==[[True,True,1]]
    d,extra=design(r,'t2','state','stock',0)
    with pytest.raises(ScienceHold,match='retired'):assess(r,f,d,admitted=(*ad,*extra))


def test_driver_override_retains_shared_natural_drive_and_no_fake_frequency():
    q,f,ad,p,rows=fixture();f=f.revoke(rows[1].id)
    for m in p['rivals']:
        m['drivers']=[dict(name='pressure',meaning='external drive',domain=[False,True])]
        m['updates']['control']=['driver','pressure']
    r=abduct(q,f,p,admitted=ad);d,extra=design(r,'t1','driver','pressure',True)
    out=assess(r,f,d,admitted=(*ad,*extra));a,b=map(json.loads,out.candidates)
    assert a['histories']==a['baseline_compatible']==8 and b['baseline_compatible']==8
    for _,_,_,w in a['paired_predictions']:
        assert dict(w[1][5])['pressure']=='true' and w[2][4]==w[2][5]
    assert sum(x[2] for x in dict(a['effects'])['p2'])==8
    d,extra=design(r,'t0','driver','pressure',True)
    with pytest.raises(ScienceHold,match='root'):assess(r,f,d,admitted=(*ad,*extra))


def test_100_random_paired_transition_tables_against_explicit_oracle():
    rng=random.Random(177)
    for _ in range(100):
        q,f,ad,p,rows=fixture();f=f.revoke(rows[1].id);tables=[]
        for m in p['rivals']:
            table=[rng.randrange(4) for _ in range(4)];tables.append(table)
            m['updates']['stock']=['map',['state','stock'],[[i,v] for i,v in enumerate(table)]]
        r=abduct(q,f,p,admitted=ad);d,extra=design(r,'t1','state','stock',3)
        result=assess(r,f,d,admitted=(*ad,*extra))
        for table,raw in zip(tables,result.candidates):
            x=json.loads(raw)
            assert x['baseline_compatible']==2
            assert dict(x['effects'])['p2']==[[table[table[1]]==3,table[3]==3,2]]
