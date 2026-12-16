import json
from types import SimpleNamespace
from fractions import Fraction
import pytest
import B138_SEMANTIC_SOLICITATION as q
from B125_SEMANTIC_ORIGINATION import digest,encode,_nominal_signal
from mastra.families import Held

class Owner:
    def __init__(self):
        self.panels={('X','Y'):[(('a','b'),2),(('c','d'),2)],('P',):[(('u',),2),(('v',),2)]}
        self.calls=[]
    def _scientific_panel(self,p):
        self.calls.append(p)
        return ('pin',p),self.panels[p]

def cut(o,name='a'):
    return dict(cut=name,pins=[(p,) for p in o.panels],basis=SimpleNamespace(frame=('generated',4)),domains={})

def signal(n,c='a'):
    s=dict(kind='UNOBSERVED_BRIDGE',scope=['X','P'],tag=n,observed_margins=[
        dict(axis='X',panel=['X','Y'],receipt=digest(('pin',('X','Y'))),states=[['a',2],['c',2]]),
        dict(axis='P',panel=['P'],receipt=digest(('pin',('P',))),states=[['u',2],['v',2]])])
    return dict(s,id=digest((c,s)))

def retest(n,c='a'):
    s=dict(kind='RETESTED_RIVAL_FAMILY',family=str(n),scope=['X'])
    return dict(s,id=digest((c,s)))

def record(c,p):
    return json.loads(encode(dict(cut=c['cut'],origin=dict(signals=[]),active_signals=[],solicitation=p)))

@pytest.mark.parametrize('limit',[1,2,3,12,32])
def test_declines_and_order(limit):
    o=Owner();c=cut(o);history=[];first=[signal(i) for i in range(25)];selected=[]
    for i in range(40):
        signals,p=q.choose(o,c,history,first if i==0 else [],[retest(1)],limit=limit,max_cells=128)
        selected.extend(s['id'] for s in signals);history.append(record(c,p))
        if not p['remaining']:break
    assert len(selected)==26 and len(set(selected))==26
    assert set(selected)=={s['id'] for s in first+[retest(1)]}
    if limit==1:assert selected[1]==retest(1)['id']
    assert q.choose(o,c,history,first,[retest(1)],limit=limit,max_cells=128)[0]==[]

def test_changed_cut_hold_then_wake():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0),signal(1)],[],limit=1,max_cells=128)
    h=[record(a,p)];b=cut(o,'b');o.panels[('P',)]=[(('u',),3),(('v',),1)]
    s,p=q.choose(o,b,h,[],[],limit=1,max_cells=128)
    assert not s and p['waiting_remaining']==1 and p['attempted']==1 and not p['dispositions'][0]['terminal']
    h.append(record(b,p));before=list(o.calls)
    s,p=q.choose(o,b,h,[signal(1)],[],limit=1,max_cells=128)
    assert not s and p['waiting_remaining']==1 and p['attempted']==0 and o.calls==before
    assert not q.ready_discovery(h,b,128)
    o.panels[('P',)]=[(('u',),2),(('v',),2)];c=cut(o,'c')
    assert q.ready_discovery(h,c,128)
    s,p=q.choose(o,c,h,[],[],limit=1,max_cells=128)
    assert len(s)==1 and s[0]['tag']==1 and p['remaining']==0
    h.append(record(c,p));assert not q.choose(o,c,h,[signal(1)],[],limit=1,max_cells=128)[0]

def test_budget_hold_and_ready_queue():
    o=Owner();a=cut(o);b=cut(o,'b');a['domains']=b['domains']={'X':('a','c'),'Y':('b','d')}
    rev=SimpleNamespace(fractures=[],profiles=[],cases=4,unresolved_pairs=[],complete_states=['a','c'],excess_brier=Fraction(0))
    result=dict(revision=rev,receipt='r',product_root='root',components=[],meanings='m')
    sig=_nominal_signal(result,('X','Y'),('X',('Y',),()),a)
    _,p=q.choose(o,a,[],[signal(0),sig,signal(1)],[],limit=1,max_cells=128);h=[record(a,p)]
    def fracture(*args,**kw):
        if kw['max_cells']<256:raise Held('cell budget')
        return result
    o.discover_concept_fractures=fracture
    s,p=q.choose(o,b,h,[],[],limit=2,max_cells=128)
    assert [v['tag'] for v in s]==[1] and p['waiting_remaining']==1 and p['attempted']==2
    h.append(record(b,p));assert not q.ready_discovery(h,b,128)
    assert q.ready_discovery(h,b,256)
    s,p=q.choose(o,b,h,[],[],limit=1,max_cells=256)
    assert s==[_nominal_signal(result,('X','Y'),('X',('Y',),()),b)] and p['remaining']==0

def test_retested_wait_failure_and_recovery():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0)],[retest(1)],limit=1,max_cells=128,retest_context='old');h=[record(a,p)]
    assert q.preferred_families(h,a,128,'old')==('1',)
    s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128,retest_context='old',failed_families=('1',))
    assert not s and p['waiting_remaining']==1 and p['attempted']==1
    h.append(record(a,p));assert q.preferred_families(h,a,128,'old')==()
    s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128,retest_context='old')
    assert not s and p['attempted']==0 and p['waiting_remaining']==1
    assert q.preferred_families(h,a,128,'new')==('1',)
    s,p=q.choose(o,a,h,[],[retest(1)],limit=1,max_cells=128,retest_context='new')
    assert s==[retest(1)] and p['remaining']==0
    h.append(record(a,p));assert q.preferred_families(h,a,128,'new')==()

def test_retested_scheduling_omission_is_not_failure():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0)],[retest(1)],limit=1,max_cells=128);h=[record(a,p)]
    s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128)
    assert not s and p['waiting_remaining']==1 and p['dispositions'][0]['reason']=='HELD_RETESTED_FAMILY_NOT_CURRENTLY_REOPENED'
    h.append(record(a,p));assert q.preferred_families(h,a,128,None)==('1',)
    s,p=q.choose(o,a,h,[],[retest(1)],limit=1,max_cells=128)
    assert s==[retest(1)] and p['remaining']==0

def test_superseded_is_terminal():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0),signal(1)],[],limit=1,max_cells=128);h=[record(a,p)]
    o.panels[('X','P')]=[(('a','u'),2),(('c','v'),2)];b=cut(o,'b')
    s,p=q.choose(o,b,h,[],[],limit=1,max_cells=128)
    assert not s and p['remaining']==0 and p['dispositions'][0]['terminal']
    h.append(record(b,p));del o.panels[('X','P')];c=cut(o,'c')
    assert not q.choose(o,c,h,[signal(1)],[],limit=1,max_cells=256)[0]

def test_legacy_recover_exact_held_item():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0),signal(1)],[],limit=1,max_cells=128);h=[record(a,p)]
    x=p['pending'][0];old=dict(presented=[],pending=[],dispositions=[dict(key=x['key'],id=x['signal']['id'],reason='HELD_DEFERRED_REVALIDATION: cap')],next_kind='DISCOVERY')
    h.append(record(a,old));assert q.recover(h)[1]==[x]
    with pytest.raises(Held,match='exact original item'):q.recover([record(a,old)])

def test_failure_without_prompt_slot_is_banked():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0),signal(1)],[retest(1)],limit=1,max_cells=128);h=[record(a,p)]
    s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128,failed_families=('1',))
    # The attempted hold consumes the only slot, but the discovery survives.
    assert not s and p['waiting_remaining']==1 and p['ready_remaining']==1
    h.append(record(a,p));s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128)
    assert len(s)==1 and s[0]['tag']==1 and p['waiting_remaining']==1

def test_legacy_hold_survives_later_legacy_checkpoint():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0),signal(1)],[],limit=1,max_cells=128);h=[record(a,p)]
    x=p['pending'][0];old=dict(presented=[],pending=[],dispositions=[dict(key=x['key'],id=x['signal']['id'],reason='HELD_DEFERRED_REVALIDATION: cap')],next_kind='DISCOVERY')
    h.append(record(a,old));h.append(record(a,dict(old,dispositions=[])))
    assert q.recover(h)[1]==[x]
    s,p=q.choose(o,a,h,[],[],limit=1,max_cells=128)
    assert len(s)==1 and p['remaining']==0

def test_failed_family_suppression_changes_only_with_context():
    o=Owner();a=cut(o);_,p=q.choose(o,a,[],[signal(0)],[retest(1)],limit=1,max_cells=128,retest_context='old');h=[record(a,p)]
    _,p=q.choose(o,a,h,[],[],limit=1,max_cells=128,retest_context='old',failed_families=('1',));h.append(record(a,p))
    assert q.blocked_families(h,a,128,'old')==('1',)
    assert q.blocked_families(h,a,128,'new')==()
    assert q.blocked_families(h,a,256,'old')==()
    assert q.blocked_families(h,cut(o,'b'),128,'old')==()
