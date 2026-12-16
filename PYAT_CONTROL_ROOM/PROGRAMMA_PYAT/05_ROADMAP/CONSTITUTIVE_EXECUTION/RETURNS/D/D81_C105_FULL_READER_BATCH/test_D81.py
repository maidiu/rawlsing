"""Full C105 reader/batch parity, controlled C103/C75, exact C104 type excerpt."""
from dataclasses import replace
from itertools import product, combinations
from types import SimpleNamespace as N, ModuleType
from random import Random
import sys
import C105_pre as old
import C105_post as new
from C104_JOINT_INQUIRY import Inquiry, Question, Receipt
from hits import minimal_hits


def install(name, **members):
    m = ModuleType(name); m.__dict__.update(members); sys.modules[name] = m
    return m


def fixture(seed):
    rng = Random(seed)
    scopes = (('s', 'old', 1, 'a'), ('t', 'old', 1, 'b'))
    unknown = tuple((sc, k) for sc in scopes for k in ('a', 'b'))
    origins = tuple(({'record':str(i)},) for i in range(2))
    offers = (('A',), ('B',))
    intent = N(offers=offers); prepared = N(intent=intent)
    queries = tuple(N(key='need'+str(i),withdrawn=w,claims=('need',),minimum=1)
                    for i,w in enumerate(((),('boss',))))
    comparison = N(prepared=prepared,queries=queries)
    position = N(key='position'); distribution=N(comparison=comparison,position=position)
    conditional=N(base=distribution)
    qs = [Question('count'+str(i),'empirical',axis,'qualified') for i,axis in enumerate(offers)]
    qs += [Question('grant'+str(i),'access',k,'qualified') for i,k in enumerate(unknown) if rng.randrange(4)]
    rng.shuffle(qs); inquiry=Inquiry(conditional,tuple(qs),'qualified')
    cases=[]; requirements=[]
    for sc,origin in zip(scopes,origins):
        for w in ((),('boss',)):
            outs=[]
            for s in ((),('a',),('b',),('a','b')):
                outs.append(N(schedules=(s,),unresolved=s,attained=('need',) if s else ()))
                requirements.append(tuple((sc,k) for k in s))
            cases.append(N(scope=sc,origins=origin,withdrawn=w,outcomes=tuple(outs)))
    laws=[]
    for j in range(3):
        cnt=tuple(((('0',),j), (('1',),2-j)))
        second=tuple(((('0',),j%2), (('1',),2-j%2)))
        laws.append(N(focus_counts=cnt,offer_counts=(cnt,second),schedules=tuple((('witness',),) if rng.randrange(3) else () for _ in requirements)))
    mat=N(cases=tuple(cases),state='COMPLETE_BOUNDED_JOINT_DISTRIBUTION')
    reading=N(request=conditional,material=mat,labels=tuple(range(len(requirements))),views=tuple((sc,('hyp',sc),('a','b')) for sc in scopes),laws=tuple(laws),state='COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    # A qualified empirical/access correlation on one grant, and a shared
    # cross-field role relation on the other. Fourth grant is truly free.
    relspec=(('r1',(offers[0],),(unknown[0],),tuple(((l.offer_counts[0],),(v,)) for j,l in enumerate(laws) for v in (False,True) if v or j!=1)),
             ('r2',(),(unknown[1],unknown[2]),(((),(False,False)),((),(True,True)))))
    rels=tuple(tuple(m.Relation(inquiry,k,axes,grants,rows,'qualified record','exact alternatives') for k,axes,grants,rows in relspec) for m in (old,new))
    receipts=[]
    for q in qs:
        vals=(False,True) if q.kind=='access' else tuple(dict.fromkeys(l.offer_counts[offers.index(q.target)] for l in laws))
        receipts.extend(Receipt(inquiry,q,v,'independent source','qualified answer') for v in vals)
    scenarios=((),)+tuple((r,) for r in receipts[:4])
    if len(receipts)>4:
        rr=next((r for r in receipts[4:] if r.question!=receipts[0].question),None)
        if rr:scenarios+=((receipts[0],rr),)
    model=('model',);pairs=tuple((N(field=N(scope=sc),origins=origin),model) for sc,origin in zip(scopes,origins))
    ad=[inquiry,conditional,distribution,position,comparison,prepared,*queries,*qs,*receipts,*rels[0],*rels[1],model]
    calls={'conditional':0,'prepare':0}
    def conditional_read(*args,**kwargs):calls['conditional']+=1;return reading
    def prepare(*args,**kwargs):calls['prepare']+=1;return prepared,pairs
    cm=install('C103_CONDITIONAL_COHORT',read=conditional_read)
    pm=install('C75_PARTICIPATION_BRIDGE',_prepare=prepare)
    install('mastra.field',minimal_hits=minimal_hits)
    return N(inquiry=inquiry,reading=reading,rels=rels,scenarios=scenarios,ad=ad,unknown=unknown,requirements=requirements,offers=offers,queries=queries,calls=calls,cm=cm,pm=pm,prepare=prepare,pairs=pairs,prepared=prepared)


def semantic(r):
    return (r.cubes,r.bounds,r.query_bounds,r.packages,r.counterexample,r.state,r.selected,r.probability)


def oracle(f,rs,r):
    worlds=[]
    remain=tuple(q for q in f.inquiry.questions if q not in {v.question for v in rs})
    for j,law in enumerate(f.reading.laws):
        counts=dict(zip(f.offers,law.offer_counts))
        for bits in product((False,True),repeat=len(f.unknown)):
            d=dict(zip(f.unknown,bits))
            def answer(q):return counts[q.target] if q.kind=='empirical' else d[q.target]
            if any(answer(v.question)!=v.value for v in rs):continue
            if any((tuple(counts[k] for k in rel.axes),tuple(d[k] for k in rel.grants)) not in rel.rows for rel in f.rels[0]):continue
            o=tuple(bool(s) and all(d[k] for k in req) for s,req in zip(law.schedules,f.requirements))
            qout=tuple(any(o[4*c+i] for i in (1,2,3)) for c in range(4))
            worlds.append((j,tuple(sorted(d.items())),o,tuple(answer(q) for q in remain),qout))
    if not worlds:
        assert r.state.startswith('INCONSISTENT') and not r.cubes
        return
    assert r.bounds==tuple((all(x),any(x)) for x in zip(*(w[2] for w in worlds)))
    expected=tuple((c.scope,f.queries[i%2].key,all(w[4][i] for w in worlds),any(w[4][i] for w in worlds)) for i,c in enumerate(f.reading.material.cases))
    assert r.query_bounds==expected,(r.query_bounds,expected)
    edges={frozenset(i for i,(x,y) in enumerate(zip(a[3],b[3])) if x!=y) for a,b in combinations(worlds,2) if a[2]!=b[2]}
    if frozenset() in edges:
        assert r.state=='COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER'
        x,y=r.counterexample
        assert any(a[:2]==x and b[:2]==y and a[2]!=b[2] and a[3]==b[3] for a in worlds for b in worlds)
    else:
        packages=[]
        for n in range(len(remain)+1):
            for inds in combinations(range(len(remain)),n):
                p=frozenset(inds)
                if all(p&e for e in edges) and not any(q<=p for q in packages):packages.append(p)
        assert r.state=='COMPLETE_BOUNDED_CORRELATED_INQUIRY'
        assert set(r.packages)=={tuple(remain[i].key for i in sorted(p)) for p in packages}
    assert r.selected is None and r.probability is None


def run():
    comparisons=0;oracles=0;budget_courts=0
    for seed in range(64):
        f=fixture(seed)
        a=tuple(old.read(None,f.inquiry,admitted=f.ad,relations=f.rels[0],receipts=rs) for rs in f.scenarios)
        assert f.calls=={'conditional':len(f.scenarios),'prepare':len(f.scenarios)}
        f.calls.update(conditional=0,prepare=0)
        b=new.read_batch(None,f.inquiry,admitted=f.ad,relations=f.rels[1],receipt_sets=f.scenarios)
        assert f.calls=={'conditional':1,'prepare':len(f.scenarios)}
        assert tuple(map(semantic,a))==tuple(map(semantic,b)),seed
        for rs,r in zip(f.scenarios,b):oracle(f,rs,r);oracles+=1
        comparisons+=len(a)
        for kw in ({'join_budget':1},{'check_budget':1},{'package_budget':1}):
            a=old.read_batch(None,f.inquiry,admitted=f.ad,relations=f.rels[0],receipt_sets=f.scenarios,**kw)
            b=new.read_batch(None,f.inquiry,admitted=f.ad,relations=f.rels[1],receipt_sets=f.scenarios,**kw)
            assert tuple(map(semantic,a))==tuple(map(semantic,b));budget_courts+=len(a)
    print(f'{comparisons} full reader-to-batch result comparisons, {oracles} exhaustive world/bounds/package oracles; {budget_courts} exact budget-result comparisons')
    # Incomplete material returns a hold despite valid live source scope.
    f=fixture(1);f.reading.state='UNSEARCHED_MATERIAL';f.reading.material=N(cases=(),state='UNSEARCHED_SCHEDULE_BUDGET')
    assert new.read_batch(None,f.inquiry,admitted=f.ad,receipt_sets=((),))[0].state=='UNSEARCHED_CONDITIONAL_SUPPORT'
    adverse=0
    for m,n in ((old,0),(new,1)):
        f=fixture(4);rs=f.scenarios[1]
        def fail(call):
            nonlocal adverse
            try:call()
            except m.RelationHold:adverse+=1;return
            raise AssertionError('accepted malformed or changed operand')
        def batch(**kw):return m.read_batch(None,f.inquiry,admitted=f.ad,relations=f.rels[n],receipt_sets=(rs,()),**kw)
        fail(lambda:batch(batch_budget=1))
        bad=replace(rs[0],source='');f.ad.append(bad)
        fail(lambda:m.read_batch(None,f.inquiry,admitted=f.ad,relations=f.rels[n],receipt_sets=((bad,),)))
        def change(*args,**kwargs):return f.prepared,((N(field=f.pairs[0][0].field,origins=('changed',)),f.pairs[0][1]),f.pairs[1])
        f.pm._prepare=change;fail(batch);f.pm._prepare=f.prepare
        def revoke(*args,**kw):
            if f.calls['prepare']>0 and rs[0] in f.ad:f.ad.remove(rs[0])
            return f.prepare(*args,**kw)
        f.calls['prepare']=0;f.pm._prepare=revoke;fail(batch)
    print(f'{adverse} malformed/admission/origin cases refused across full modules; incomplete material held')

if __name__=='__main__':run()
