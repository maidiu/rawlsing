from dataclasses import replace
from B94_RETAINED_REFINEMENT_CYCLE import CompleteFrame,cycle,receive
from test_B80_COMPOSITION_DISCOVERY import rows
from test_B87_CONTEXT_REFINEMENT import frames,AX,DOM
import pytest


def fixture(adverse=False):
    t=tuple([((r[0],r[1],e,*r[2:]),n) for r,n in f for e in (0,1)] for f in rows())
    data=t+frames()+frames(adverse)
    return tuple(CompleteFrame(f'f{i}',tuple(f),sum(n for _,n in f)) for i,f in enumerate(data))


def run(data,**kw):
    options=dict(training_options={'max_order':2,'scope_budget':6},revision_options={'max_order':1,'scope_budget':1}); options.update(kw)
    return cycle(data,AX,('C','D','N'),('E',),'K','X','Y',DOM,(1,),(1,),**options)


def test_complete_cycle_keeps_training_and_revision_fixed_under_adverse_validation():
    a=run(fixture()); b=run(fixture(True))
    assert a['status']==b['status']=='ASSESSED'
    assert a['training']==b['training'] and a['revision']==b['revision'] and a['grammar']==b['grammar']
    assert a['training']['law'].context==('C','D') and a['revision']['proposals'][0].scope==('C','D','E')
    x={r.name:s for r,s,_,_ in a['validation']['classification']}; y={r.name:s for r,s,_,_ in b['validation']['classification']}
    assert x['parent:local']==y['parent:local']=='NECESSARY'
    assert x['refinement0:local']=='NECESSARY' and y['refinement0:local']=='IMPOSSIBLE'
    assert y['refinement0:reversed']=='NECESSARY'
    assert a['observed_complete_case_n']==tuple(f.observed_n for f in fixture())


def test_no_nomination_never_promotes_validation_to_training():
    data=fixture(); data=(data[0],replace(data[0],name=data[1].name),*data[2:]); r=run(data)
    assert r['status']=='NO_STABLE_NOMINATION' and r['validation'] is None and r['revision'] is None


def test_reuse_partial_and_denominator_rejected():
    f=fixture()
    with pytest.raises(ValueError,match='six distinct'): run((*f[:-1],replace(f[-1],name=f[0].name)))
    with pytest.raises(ValueError,match='denominator'): run((*f[:-1],replace(f[-1],observed_n=f[-1].observed_n+1)))
    r,n=f[-1].rows[0]
    with pytest.raises(ValueError,match='unmapped'): run((*f[:-1],replace(f[-1],rows=(((*r[:-1],None),n),*f[-1].rows[1:]))))
    with pytest.raises(ValueError,match='outside'): run(f,training_options={'left_n':4})


def test_exact_actual_retained_refinement_cycle(tmp_path):
    # Actual generated retained products, not an original empirical release.
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request
    roles=('X','Z','W','Y','P'); ss=[]
    for i in range(6):
        path=tmp_path/f'cycle{i}'; path.mkdir(); e=acquire(path,'ALIGNED' if i%2==0 else 'OPPOSED',edition_suffix=f'-B94-{i}')
        s=study(e); cold,_,_=issue_followup(e,targets=tuple('XWYZP')); s.acquired.append(cold); p=s.learn('XWYZP'); e['path'].unlink(); read=s._scientific_panel(p.axes)
        ss.append((s,p,read))
    s,p,read=ss[0]; d={a:tuple(dict.fromkeys(r[p.axes.index(a)] for r,n in read[1])) for a in roles}; req=[]
    for t,q,v in ss[1:]:
        x=Correspondence(read[0],v[0],tuple((k,k,tuple((z,z) for z in d[k])) for k in roles),'generated test-only state correspondence'); req.append(Request(t,q.axes,x))
    def run(requests=tuple(req)):
        return receive(s,p.axes,read[0],tuple(f'f{i}' for i in range(6)),requests,('X',),('Z',),'W','Y','P',d,(d['Y'][1],),(d['P'][1],),
            training_options={'max_order':1,'scope_budget':1},revision_options={'max_order':1,'scope_budget':1})
    v=run(); assert v['observed_complete_case_n']==(16,)*6 and v['status']=='NO_STABLE_NOMINATION'
    assert v['owner_pins']==tuple(read[0] for _,_,read in ss) and all(t.calls==0 for t,_,_ in ss)
    with pytest.raises(Held,match='distinct'): run((*req[:-1],req[0]))
    resolver=ss[-1][0].acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)): run()
