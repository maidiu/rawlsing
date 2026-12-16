from dataclasses import dataclass, asdict, is_dataclass, replace
from hashlib import sha256
from json import dumps
from pathlib import Path
from collections import namedtuple
from random import Random
from statistics import median
from time import perf_counter
from copy import deepcopy
import gc, math
from records import material as m, gate as g, history as h, role as r

P=Path(__file__).parent
def load(name):
    ns=dict(globals());exec((P/name).read_text(),ns);return ns
old,new=load('pre.py'),load('post.py')

def fixture(seed,width=4):
    rnd=Random(seed);resources=tuple(m.Resource('r'+str(i),'unit','account') for i in range(3));domains=tuple(m.RecipeDomain('work',x.key,(0,2),(1,3),'warrant') for x in resources)
    premise=m.Premise('site','regime',10,resources,domains,'warrant')
    ledgers=tuple(m.Ledger('l'+str(i),'regime',i,resources[i%3].key,(('work',1),),10,9,11,(0,0),(0,0),'receipt','complete') for i in range(width))
    recipes=tuple(tuple(m.Recipe('work',x.key,j%3,j%2+1) for x in resources) for j in range(width))
    discovery=m.Discovery(premise,ledgers,recipes,'COMPLETE',width)
    gp=g.GatePremise('site','regime','gate',10,('a','b','c'),'warrant');ds=tuple(g.Decision(str(i),gp,i,('a','b'),bool(i%2),'receipt','complete') for i in range(width))
    rule=g.GateRule((('a',),('b','c')));gd=g.GateDiscovery(gp,ds,(rule,), (('a',),),(('b',),),'COMPLETE',width)
    e=h.Epoch(10,premise,ledgers,(h.GateEvidence(gp,ds),),'warrant');hi=h.HistoryIntent('site',(e,),1,'correspondence','product')
    states=tuple(h.State(x,(('gate',rule),)) for x in recipes)
    formation=h.Formation(hi,((discovery,(gd,)),),(states,),(((0,0),),),(),0,width,'COMPATIBLE_BOUNDED_FORMATIONS')
    filing=g.Filing('f',('a',),'warrant');t=r.Template('t','work',('worker',),(),('worker',),(),(('worker',1),),'gate','office',(filing,),'warrant')
    windows=tuple(r.Window('t',20+i,11+i,True,'warrant') for i in range(width));access=tuple(r.Access(x,rnd.choice((True,False,None)),'receipt','warrant') for x in ('a','b','c'))
    menus=tuple(r.RoleMenu('t',w.tick,'worker',access,'warrant') for w in windows)
    search=r.Search(formation,'edition',tuple((x.key,10) for x in resources),(t,),windows,menus,(),(),'warrant')
    binding=g.GateBinding(gd,'activity',11,'office','warrant');fm=g.FilingMenu(binding,(filing,),'warrant')
    return search,formation,discovery,binding,fm,r.Assignment('t',20,(('worker','a'),)),rule

def result(ns,x):
    try:return ('ok',ns['digest'](x))
    except Exception as e:return ('error',type(e).__name__,str(e))
def check(x):
    a,b=result(old,x),result(new,x);assert a==b,(a,b,type(x));return a

def court():
    count=0
    for seed in range(160):
        fs=fixture(seed,1+seed%8)
        for x in (*fs,(fs[0],fs[0],fs[1]),(fs[2],fs[3],fs[4])):
            check(x);count+=1
        # Changed mutable source records must not retain any old identity.
        x=fs[0];assert check(x)!=check(replace(x,warrant='changed'))
    print(count,'complete native-shape record and repeated graph digest comparisons; 160 changed-warrant controls')
    @dataclass(frozen=True)
    class Foreign:
        data:object
    N=namedtuple('N','a b')
    class S(str):pass
    class Counter:
        calls=0
        def __deepcopy__(self,memo):Counter.calls+=1;return {'copied':True}
    vals=[None,1,True,1.5,float('nan'),float('inf'),'é',S('sub'),(),{},[1,2],{1:2,'a':3},N(1,2),Foreign([1,2]),Foreign(Counter()),{1,2},b'bytes',replace(fixture(0)[0],warrant=Counter()),replace(fixture(0)[0],warrant=['mutable'])]
    for x in vals:
        Counter.calls=0;a=result(old,x);calls=Counter.calls;Counter.calls=0;b=result(new,x);assert a==b and calls==Counter.calls,(a,b,type(x),calls,Counter.calls)
    s=replace(fixture(0)[0],warrant=['a']);a=check(s);s.warrant.append('b');assert check(s)!=a
    # Frozen dataclass with object cycle: preserve original refusal type.
    s=fixture(0)[0];object.__setattr__(s,'history',s)
    assert result(old,s)[1]==result(new,s)[1]=='RecursionError'
    print(len(vals),'fallback/primitive comparisons including deepcopy effects; mutable reentry and cycle refusal')
    # Verify the optimized branch really runs on representative native graphs.
    for x in fixture(0):assert dumps(new['_immutable_digest_value'](x),sort_keys=True,separators=(',',':'))==dumps(old['_digest_value'](x),sort_keys=True,separators=(',',':'))

def bench():
    for name,records in [('small',tuple(fixture(i)[5] for i in range(4000))),('historical',tuple(x for i in range(80) for x in fixture(i,12)[:5]))]:
        expected=tuple(old['digest'](x) for x in records);times=[[],[]]
        for trial in range(6):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();out=tuple((old,new)[i]['digest'](x) for x in records);times[i].append(perf_counter()-start);assert out==expected;del out
        print(name,len(records),'digests, balanced six trials',*[round(median(t),6) for t in times], 'raw',times)
if __name__=='__main__':court();bench()
