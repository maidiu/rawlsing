from dataclasses import dataclass, asdict, is_dataclass, replace
from hashlib import sha256
from json import dumps
from pathlib import Path
from itertools import combinations, product, permutations
from statistics import median
from time import perf_counter
from random import Random
from math import factorial
import gc
from records_more import material as m, gate as g, history as h, role as r, terminal as t, joined as j, lineage as l, revision as v, course as c, relation as rel
import test_D103 as prior
P=Path(__file__).parent
class DiscoveryHold(ValueError):pass
class _Bound(Exception):pass
def _nat(x):return type(x) is int and x>=0
KINDS=('resources','accounts','practices','gates','controllers')
exec((P/'c86_owner.py').read_text())

def load(name):
    ns=dict(globals());exec((P/name).read_text(),ns);return ns
old,mid,new=load('incumbent.py'),load('D103.py'),load('post.py')

def graph(seed,width):
    search,formation,disc,binding,filing,_,rule=prior.fixture(seed,width)
    op=m.Opportunity('work','work',20,('a',),('b',),'independently modeled receipt',None)
    schedule=m.Schedule(disc.premise,'edition',search.stocks,(op,),'schedule')
    con=g.Constitution(disc,schedule,(binding,),'constitution',(filing,))
    p=r.Prepared(search,((r.Assignment('t',20,(('worker','a'),)),op),),schedule,con,1,0,100,100,100,'COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES')
    term=t.TerminalIntent(formation,con,'warrant',p)
    answer=v.Answer('t',20,'worker','a',False,'receipt','independent')
    batch=v.Batch(term,(answer,),'revision')
    if seed%2:
        rev=v.Revision(v.Prepared(batch,search,(('t',20,'worker','a'),),(),(),'COMPLETE'),p)
        term=replace(term,derivation=rev)
    components=tuple(j.Component(term,j.IdentityMap(name,(('r0','r0'),),(('work','shared'),),(('a','a'),('b','b')),(),'map')) for name in ('work','home'))
    origins=j.HistoricalCompatibility((j.JointOrigin(tuple(j.OriginChoice((name,),(),formation.states[0][0]) for name in ('work','home'))),),'history')
    root=j.JoinIntent('site','joint',10,components,None,'joint',(j.SharedAuthority('shared',('work','home'),'both'),),origins)
    s=c.Search(root,(c.Need('need','a',(c.Stage((('work','t','worker'),),20,20,'stage'),),(),'need'),),'reproduction')
    return root,s,(('work',batch),('home',batch))

def lineage_fixture(n,seed=0):
    rng=Random(seed);es=[]
    for tick in (1,2):
        resources=tuple(m.Resource('r'+str(i),'unit','account') for i in range(n));ds=tuple(m.RecipeDomain('work',r.key,(0,1),(0,1),'domain') for r in resources)
        p=m.Premise('site','regime',tick,resources,ds,'warrant');g0=g.GatePremise('site','regime','gate',tick,tuple('c'+str(i) for i in range(n)),'warrant')
        es.append(h.Epoch(tick,p,(),(h.GateEvidence(g0,()),),'warrant'))
    ov,nv=map(_vocabulary,es);menus=[]
    for k in KINDS:
        links=tuple((a,b) for a,b in product(sorted(ov[k]),sorted(nv[k])) if seed==0 or a==b or rng.randrange(3))
        menus.append(l.Menu(k,links,(),(),1,1,False,'independent candidate relation'))
    adj=l.Adjacent(1,2,tuple(menus),(),(),'independent adjacency');s=l.Search('site',tuple(es),(adj,),0,'correspondence','product','search')
    return s,source_dependencies(s)

def lineage_run(version,s,ad,**limits):
    ns=dict(globals(),Search=l.Search,Prepared=l.Prepared,Adjacent=l.Adjacent,Menu=l.Menu,Member=l.Member,GroupFact=l.GroupFact,BoundaryFact=l.BoundaryFact,Epoch=h.Epoch,Lineage=h.Lineage,Continuity=h.Continuity,HistoryIntent=h.HistoryIntent)
    count=[0]
    def counted(x):count[0]+=1;return old['digest'](x)
    ns['digest']=counted
    if version=='post':
        # Count completed actual normalization attempts, not cache hits.
        original=new['_immutable_digest_value']
        def normalize(x):count[0]+=1;return original(x)
        new['_immutable_digest_value']=normalize;m._LocalDigest=new['_LocalDigest']
    exec((P/f'c86_{version}.py').read_text(),ns)
    try:return ns['prepare'](s,admitted=ad,**limits),count[0]
    finally:
        if version=='post':new['_immutable_digest_value']=original

def relation_run(version,root,batches,groups):
    ns=dict(globals(),Relation=rel.Relation,inquiry='inquiry',root=root,batches=batches,groups=groups,digest=old['digest'])
    m._LocalDigest=new['_LocalDigest'];exec('def run():\n'+(P/f'c107_{version}.py').read_text()+'    return relations\n',ns);return ns['run']()

def court():
    for seed in range(80):
        root,s,batches=graph(seed,1+seed%6)
        for x in (root,s,(root,batches)):
            expected=old['digest'](x);assert mid['digest'](x)==new['digest'](x)==expected
            assert new['_LocalDigest']()(x)==expected
            assert dumps(new['_immutable_digest_value'](x),sort_keys=True,separators=(',',':'))==dumps(old['_digest_value'](x),sort_keys=True,separators=(',',':'))
        assert new['digest'](replace(s,warrant='new'))!=new['digest'](s)
        groups=tuple(((('scope',str(k)),),((True,), (False,))) for k in range(seed%12))
        assert relation_run('pre',root,batches,groups)==relation_run('post',root,batches,groups)
    print('240 joined root/course/root-batch exact digest and JSON cases, 80 changed-warrant and exact C107 relation construction comparisons')
    n=0
    for seed in range(80):
        s,ad=lineage_fixture(1+seed%4,seed)
        for limits in ({'group_budget':1},{'node_budget':2},{'family_budget':1},{'family_budget':64},{}):
            x,ac=lineage_run('pre',s,ad,**limits);y,bc=lineage_run('post',s,ad,**limits);assert x==y and ac>=bc;n+=1
    s,ad=lineage_fixture(4);x,ac=lineage_run('pre',s,ad);y,bc=lineage_run('post',s,ad)
    assert x==y and len(y.candidates)==factorial(4)**2 and ac==5+factorial(4)**2 and bc==1
    pairs={(tuple((a.before,a.after) for a in c.resources),tuple((a.before,a.after) for a in c.controllers)) for q in y.candidates for c in q.continuities}
    assert len(pairs)==factorial(4)**2
    print(n,'full C86 prepare/budget comparisons; complete 4x4 lineage 576 hypotheses, digest work',ac,'->',bc)
    # Mutable/foreign descendants must take cold path on every request.
    class Foreign:
        calls=0
        def __deepcopy__(self,memo):Foreign.calls+=1;return 'foreign'
    q=replace(s.adjacent[0],warrant=Foreign());z=replace(s,adjacent=(q,));ad=source_dependencies(z)
    Foreign.calls=0;x,_=lineage_run('pre',z,ad);calls=Foreign.calls;Foreign.calls=0;y,_=lineage_run('post',z,ad);assert x==y and Foreign.calls==calls
    memo=new['_LocalDigest']();root,ss,batches=graph(0,4);mutable=replace(ss,warrant=['one']);a=memo(mutable);mutable.warrant.append('two');assert memo(mutable)!=a
    for version in ('pre','post'):
        try:lineage_run(version,s,tuple(x for x in source_dependencies(s) if x is not s.adjacent[0]))
        except DiscoveryHold:pass
        else:raise AssertionError('unadmitted adjacency')
    print('foreign deepcopy replay, mutable reentry, two revoked-adjacency refusals')

def bench():
    s,ad=lineage_fixture(4);root,ss,batches=graph(0,12);groups=tuple(((('scope',str(k)),),((True,), (False,))) for k in range(32))
    for name,fn in [('C86',lambda ver:lineage_run(ver,s,ad)[0]),('C107 relation construction',lambda ver:relation_run(ver,root,batches,groups))]:
        expected=fn('pre');times=[[],[]]
        for trial in range(6):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();out=fn(('pre','post')[i]);times[i].append(perf_counter()-start);assert out==expected;del out
        print(name,'balanced six trials',*[round(median(t),6) for t in times],'raw',times)
    graphs=tuple(graph(i,12)[1] for i in range(40));expected=tuple(old['digest'](x) for x in graphs);times=[[],[],[]]
    for order in ((0,1,2),(2,1,0),(1,2,0),(0,2,1),(2,0,1),(1,0,2)):
        for i in order:
            gc.collect();start=perf_counter();out=tuple((old,mid,new)[i]['digest'](x) for x in graphs);times[i].append(perf_counter()-start);assert out==expected;del out
    print('40 full joined C99 search digests, incumbent/D103/D105',*[round(median(t),6) for t in times],'raw',times)
if __name__=='__main__':court();bench()
