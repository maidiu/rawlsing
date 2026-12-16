"""B136 controlled scheduling and live-revalidation court; no actual Study."""
import json
from types import SimpleNamespace
import pytest
import B136_SEMANTIC_SOLICITATION as q
from B125_SEMANTIC_ORIGINATION import digest,encode
from mastra.families import Held

class Owner:
    def __init__(self):
        self.panels={('X','Y'):[(('a','b'),2),(('c','d'),2)],
                     ('P',):[(('u',),2),(('v',),2)]}
        self.calls=[]
    def _scientific_panel(self,p):
        self.calls.append(p)
        return ('pin',p),self.panels[p]

def cut(owner,name='a'):
    return dict(cut=name,pins=[(p,) for p in owner.panels],
                basis=SimpleNamespace(frame=('generated',4)),domains={})

def signal(n,c='a'):
    s=dict(kind='UNOBSERVED_BRIDGE',scope=['X','P'],tag=n,
        observed_margins=[
          dict(axis='X',panel=['X','Y'],receipt=digest(('pin',('X','Y'))),states=[['a',2],['c',2]]),
          dict(axis='P',panel=['P'],receipt=digest(('pin',('P',))),states=[['u',2],['v',2]])])
    return dict(s,id=digest((c,s)))

def retest(n,c='a'):
    s=dict(kind='RETESTED_RIVAL_FAMILY',family=str(n),scope=['X'])
    return dict(s,id=digest((c,s)))

def record(c,packet,selected):
    return json.loads(encode(dict(cut=c['cut'],origin=dict(signals=[]),
                              active_signals=[],solicitation=packet)))

@pytest.mark.parametrize('limit',[1,2,3,12,32])
def test_declines_do_not_drop_or_repeat(limit):
    o=Owner();c=cut(o);history=[];first=[signal(i) for i in range(25)]
    selected=[]
    for i in range(40):
        signals,p=q.choose(o,c,history,first if i==0 else [],[retest(1)],limit=limit,max_cells=128)
        selected.extend(s['id'] for s in signals)
        history.append(record(c,p,signals))
        if not p['remaining']:break
    assert len(selected)==26 and len(set(selected))==26
    assert set(selected)=={s['id'] for s in first+[retest(1)]}
    assert p['remaining']==0
    if limit==1:assert selected[1]==retest(1)['id']
    assert q.choose(o,c,history,first,[retest(1)],limit=limit,max_cells=128)[0]==[]

def test_resume_and_changed_cut():
    o=Owner();a=cut(o);signals,p=q.choose(o,a,[],[signal(0),signal(1),signal(2)],[],
                                         limit=1,max_cells=128)
    h=[record(a,p,signals)]
    b=cut(o,'b')
    one,p1=q.choose(o,b,h,[],[],limit=1,max_cells=128)
    assert one[0]['id']!=signal(1)['id'] and one[0]['tag']==1
    assert o.calls==[('X','Y'),('P',)]
    h.append(record(b,p1,one))
    o.panels[('X','P')]=[(('a','u'),2),(('c','v'),2)]
    c=cut(o,'c')
    none,p2=q.choose(o,c,h,[],[],limit=1,max_cells=128)
    assert none==[] and p2['remaining']==0
    assert p2['dispositions'][0]['reason']=='SUPERSEDED_FULL_JOINT_RETAINED'

def test_changed_face_refused_and_legacy_recovered():
    o=Owner();a=cut(o);legacy=dict(cut='a',origin=dict(signals=[signal(0),signal(1)]),
                                   active_signals=[signal(0)])
    o.panels[('P',)]=[(('u',),3),(('v',),1)]
    b=cut(o,'b')
    none,p=q.choose(o,b,[legacy],[],[],limit=1,max_cells=128)
    assert none==[] and p['remaining']==0 and p['legacy_ambiguous_records']==1
    assert p['dispositions'][0]['reason'].startswith('HELD_DEFERRED_REVALIDATION')
    assert q.choose(o,b,[legacy,record(b,p,none)],[],[],limit=1,max_cells=128)[0]==[]

def test_retested_rebind_and_exact_prior_identity():
    o=Owner();a=cut(o)
    signals,p=q.choose(o,a,[],[signal(0)],[retest(1)],limit=1,max_cells=128)
    h=[record(a,p,signals)];b=cut(o,'b')
    signals,p=q.choose(o,b,h,[],[retest(1,'b')],limit=1,max_cells=128)
    assert signals==[retest(1,'b')] and p['remaining']==0
    assert p['presented'][0]['prior_id']==retest(1)['id']
    h.append(record(b,p,signals))
    assert q.choose(o,b,h,[],[retest(1,'b')],limit=1,max_cells=128)[0]==[]

def test_bound_before_presentation():
    o=Owner();a=cut(o)
    with pytest.raises(Held,match='backlog'):
        q.choose(o,a,[],[signal(i) for i in range(q.CAP+1)],[],limit=1,max_cells=128)

def test_proper_faces_and_nominal_changed_cut():
    from B125_SEMANTIC_ORIGINATION import _nominal_signal
    o=Owner()
    o.panels[('X','P')]=[(('a','u'),2),(('c','v'),2)]
    o.panels[('Y','P')]=[(('b','u'),2),(('d','v'),2)]
    a=cut(o);b=cut(o,'b')
    faces=[]
    for p,rows in o.panels.items():
        if len(p)==2:
            faces.append(dict(axes=list(p),panel=list(p),receipt=digest(('pin',p)),
                              cells=[[list(r),n] for r,n in rows]))
    s=dict(kind='UNOBSERVED_HIGHER_ORDER_JOINT',scope=['X','Y','P'],observed_faces=faces)
    s=dict(s,id=digest(('a',s)))
    live,why=q.refresh(o,b,q.item(s,'a'),max_cells=128)
    assert why is None and live['id']!=s['id'] and live['observed_faces']==faces
    o.panels[('Y','P')]=[(('b','u'),1),(('d','v'),3)]
    with pytest.raises(Held,match='proper-face'):
        q.refresh(o,b,q.item(s,'a'),max_cells=128)
    # Same incumbent fracture projection function is reused, not a second
    # approximation of its semantics. Changed result with same receipt held.
    from fractions import Fraction
    rev=SimpleNamespace(fractures=[],profiles=[],cases=4,unresolved_pairs=[],
                        complete_states=['a','c'],excess_brier=Fraction(0))
    result=dict(revision=rev,receipt='r',product_root='root',components=[],meanings='m')
    scope=('X',('Y',),())
    a['domains']=b['domains']={'X':('a','c'),'Y':('b','d')}
    sig=_nominal_signal(result,('X','Y'),scope,a)
    o.discover_concept_fractures=lambda *args,**kwargs:result
    live,why=q.refresh(o,b,q.item(sig,'a'),max_cells=128)
    assert why is None and live==_nominal_signal(result,('X','Y'),scope,b)
    rev.excess_brier=Fraction(1,2)
    with pytest.raises(Held,match='nominal description'):
        q.refresh(o,b,q.item(sig,'a'),max_cells=128)
