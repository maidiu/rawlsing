"""Exact C93 prepare and role traversal; generated native records, controlled history owner."""
from dataclasses import dataclass, asdict, is_dataclass, replace
from hashlib import sha256
from json import dumps
from itertools import product, combinations
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
import gc
from records_more import material as m, gate as g, history as h, role as r, terminal as t, lineage as l
import test_D103 as prior

P=Path(__file__).parent
class DiscoveryHold(ValueError):pass
def _nat(x):return type(x) is int and x>=0

# Exact C93 dependency traversal for single formation; plural history source
# helpers are not invoked in this generated court.
Family=l.Family;Formation=h.Formation

def _history_dependencies(h):
    if type(h) is Family:
        return (h,h.prepared,*source_dependencies(h.prepared.search),*candidate_dependencies(h.prepared),*h.formations)
    if type(h) is not Formation:raise DiscoveryHold('unbound situated historical support')
    i=h.intent
    return (h,i,*(x for e in i.epochs for x in (e,e.material,*e.material.resources,*e.material.domains,*e.ledgers,
            *(v for g in e.gates for v in (g,g.premise,*g.decisions)))),
            *(x for c in i.continuities for x in (c,*(g for k in ('resources','accounts','practices','gates','controllers') for g in getattr(c,k)))))


def _source_dependencies(s):
    return (s,*_history_dependencies(s.history),*s.templates,*s.windows,*s.menus,*s.constraints,*s.collisions,
            *(a for m in s.menus for a in m.candidates),*(f for t in s.templates for f in t.filings))


def _terminal(s,admitted,history_limits,lineage_limits):
    # Explicit controlled owner: actual C93 validates all source and role
    # inputs and performs all construction; no actual C72 history replay.
    if type(s.history) is not Formation or s.history not in admitted or lineage_limits is not None:
        raise DiscoveryHold('controlled historical refusal')
    return s.history.discoveries[-1]


def load(version, count=False):
    ns=dict(globals());ns.update(vars(r));ns.update(Opportunity=m.Opportunity,Schedule=m.Schedule,Filing=g.Filing,GateBinding=g.GateBinding,FilingMenu=g.FilingMenu,Constitution=g.Constitution)
    # Excerpts define functions in the same namespace; avoid altering owner
    # declarations or the retained canonicalization source.
    exec((P/'post.py').read_text(),ns)
    calls=[0,0]
    if count:
        original=ns['digest'];normal=ns['_immutable_digest_value']
        def digest(x):calls[0]+=1;return original(x)
        def norm(x):calls[1]+=1;return normal(x)
        ns['digest']=digest;ns['_immutable_digest_value']=norm
    m._LocalDigest=ns['_LocalDigest']
    exec((P/'role_rows.py').read_text(),ns)
    exec((P/f'c93_{version}.py').read_text(),ns)
    return ns['prepare'],calls


def fixture(seed,width=3,windows=3,*,empty=False,ungated=False,foreign=False):
    rnd=Random(seed)
    s,f,_,_,_,_,_=prior.fixture(seed,3)
    base=s.templates[0]
    templates=tuple(replace(base,key=k,roles=('worker','assistant'),distinct=(('worker','assistant'),) if seed%2 else (),requires=(('r0',1),),burdens=(('worker',1),('assistant',2)),gate=None if ungated else base.gate,office=None if ungated else base.office,filings=() if ungated else base.filings) for k in ('t','u'))
    ws=tuple(r.Window(t.key,20+i,None if ungated else 11+i,seed%3==0,'window') for t in templates for i in range(windows))
    menus=[];cs=[]
    for w in ws:
        for role in ('worker','assistant'):
            candidates=tuple(r.Access('b'+str(k),rnd.choice((True,False,None)),'source '+str(k),'qualified') for k in range(width)) if not empty else ()
            menus.append(r.RoleMenu(w.template,w.tick,role,candidates,'bounded'))
        if seed%4==0:
            cs.append(r.Constraint(w.template,w.tick,('worker','assistant'),tuple((a.bearer,b.bearer) for a,b in product(menus[-2].candidates,menus[-1].candidates) if rnd.randrange(3)),'relation'))
    collisions=(r.Collision('same time',(('t','worker'),('u','assistant')),'bounded collision'),) if seed%3 else ()
    if foreign:
        # Foreign subclass retains asdict/deepcopy and equality semantics.
        class Text(str):pass
        templates=tuple(replace(t,warrant=Text(t.warrant)) for t in templates)
    s=replace(s,templates=templates,windows=ws,menus=tuple(menus),constraints=tuple(cs),collisions=collisions)
    return s,_source_dependencies(s)


def result(ver,s,ad,**kw):
    fn,c=load(ver,True)
    try:return fn(s,admitted=ad,**kw),c
    except DiscoveryHold as e:return ('held',str(e)),c


def court():
    n=0;states=set();calls=[]
    for seed in range(48):
        s,ad=fixture(seed,1+seed%4,1+seed%3,empty=seed%11==0,ungated=seed%13==0,foreign=seed%7==0)
        for kw in ({},{'node_budget':1},{'opportunity_budget':1},{'collision_budget':1},{'node_budget':32,'opportunity_budget':20,'collision_budget':128}):
            a,ac=result('pre',s,ad,**kw);b,bc=result('post',s,ad,**kw);assert a==b,(seed,kw,a,b);states.add(a.state);n+=1
            calls.append((ac[0],bc[0],bc[1]))
    for seed in range(8):
        s,ad=fixture(seed)
        cases=(replace(s,stocks=()),replace(s,menus=s.menus[:-1]),replace(s,templates=(*s.templates,s.templates[0])),replace(s,windows=(*s.windows,s.windows[0])),replace(s,warrant=''))
        for z in cases:
            a,_=result('pre',z,_source_dependencies(z));b,_=result('post',z,_source_dependencies(z));assert a==b and a[0]=='held';n+=1
        a,_=result('pre',s,tuple(x for x in ad if x!=s.menus[0]));b,_=result('post',s,tuple(x for x in ad if x!=s.menus[0]));assert a==b and a[0]=='held';n+=1
    print(n,'complete prepare/budget/refusal comparisons;',sorted(states))
    # Access revision changes receipt and permission, but not dated gate identity.
    s,ad=fixture(1,3,2);a,_=result('pre',s,ad);menu=s.menus[0];v=menu.candidates[0]
    z=replace(s,menus=(replace(menu,candidates=(replace(v,available=not v.available,receipt='new independent receipt'),*menu.candidates[1:])),*s.menus[1:]));b,_=result('post',z,_source_dependencies(z));c,_=result('pre',z,_source_dependencies(z));assert b==c and a.constitution.gates==b.constitution.gates and a.schedule!=b.schedule
    print('exact stable dated gate/channel identity and changed source receipt after access revision')
    # Custom deepcopy effects must occur at every original digest invocation.
    class Foreign:
        calls=0
        def __deepcopy__(self,memo):Foreign.calls+=1;return 'foreign-warrant'
    s,ad=fixture(1,3,2);s=replace(s,templates=(replace(s.templates[0],warrant=Foreign()),s.templates[1]));ad=_source_dependencies(s)
    Foreign.calls=0;a,_=result('pre',s,ad);count=Foreign.calls;Foreign.calls=0;b,_=result('post',s,ad);assert a==b and Foreign.calls==count,(count,Foreign.calls)
    print('foreign deepcopy parity',count)


def bench():
    for width,windows in ((2,2),(8,8)):
        s,ad=fixture(2,width,windows);a,ac=result('pre',s,ad);b,bc=result('post',s,ad);assert a==b
        times=[[],[]]
        for trial in range(6):
            for i in ((0,1) if trial%2==0 else (1,0)):
                fn,_=load(('pre','post')[i]);gc.collect();start=perf_counter();out=fn(s,admitted=ad);times[i].append(perf_counter()-start);assert out==a;del out
        print('generated complete C93 prepare',len(a.assignments),'assignments',a.visited,'logical visits',a.collision_checks,'pair checks, digest entry counts',ac,bc,'balanced six trials',*[round(median(v),6) for v in times],'raw',times)

if __name__=='__main__':court();bench()
