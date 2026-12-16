"""Actual C105 read and batch against D73's generated upstream fixture."""
import itertools as it
import statistics,time
from dataclasses import replace
from types import SimpleNamespace as N
import test_D73 as fixture
import C105_D74 as old
import C105_CORRELATED_ACCESS as new
from role_projection import _project
from C104_JOINT_INQUIRY import Receipt
from C103_CONDITIONAL_COHORT import evaluate,query_bounds
import C103_CONDITIONAL_COHORT as c103
import sys


def relation(m,i,scope):
    # Both activities need the same dated cell, plus a different local cell.
    before={'shared':None,'care':None,'second':None}
    req={(scope,'care'):('shared','care'),(scope,'second'):('shared','second')}
    groups,visited=_project(req,before,{'shared':None,'care':None,'second':True},8)
    assert visited==4
    rel=tuple(m.Relation(i,f'role{j}',(),gs,tuple(((),row) for row in rows),'generated role source','complete conditional relation') for j,(gs,rows) in enumerate(groups))
    return rel


def oracle(r,i,receipts):
    reading=r.conditional;offers=i.base.base.comparison.prepared.intent.offers
    unknown=tuple((s,k) for s,_,keys in reading.views for k in keys)
    remaining=tuple(q for q in i.questions if q not in {x.question for x in receipts})
    worlds=[]
    for j,law in enumerate(reading.laws):
        for bits in it.product((False,True),repeat=len(unknown)):
            d=dict(zip(unknown,bits));counts=dict(zip(offers,law.offer_counts))
            if any(not any(tuple(frozenset(counts[a]) for a in rel.axes)==tuple(map(frozenset,margins)) and tuple(d[g] for g in rel.grants)==vals for margins,vals in rel.rows) for rel in r.relations):continue
            def answer(q):return d[q.target] if q.kind=='access' else frozenset(counts[q.target])
            if any(answer(x.question)!=(x.value if x.question.kind=='access' else frozenset(x.value)) for x in receipts):continue
            decisions=tuple((*k,v) for k,v in d.items())
            worlds.append((tuple(answer(q) for q in remaining),tuple(x[0] for x in evaluate(reading,j,decisions)),query_bounds(reading,j,decisions)))
    if not worlds:
        assert r.state=='INCONSISTENT_JOINT_RELATIONS_OR_RECEIPTS'
        return
    assert r.bounds==tuple((all(col),any(col)) for col in zip(*(w[1] for w in worlds)))
    assert r.query_bounds==tuple((*col[0][:2],all(x[2] for x in col),any(x[3] for x in col)) for col in zip(*(w[2] for w in worlds)))
    packages=[]
    for n in range(len(remaining)+1):
        for p in it.combinations(range(len(remaining)),n):
            if any(set(k)<=set(p) for k in packages):continue
            if all(a[1]==b[1] or any(a[0][k]!=b[0][k] for k in p) for a,b in it.combinations(worlds,2)):packages.append(p)
    assert set(r.packages)=={tuple(remaining[k].key for k in p) for p in packages}
    assert r.selected is None and r.probability is None


def semantic(r):
    return (r.state,r.bounds,r.query_bounds,r.packages,tuple(sorted((r.conditional.laws[j].focus_counts,c) for j,c in r.cubes)))


def main():
    f,study,i,ad,calls=fixture.prepare_fixture(fixture.new)
    prior=c103.read(study,i.base,admitted=ad)
    j=next(j for j,l in enumerate(prior.laws) if dict(l.focus_counts)[(1,1)]==1)
    count=Receipt(i,i.questions[2],prior.laws[j].offer_counts[2],'count source','receipt')
    grant=Receipt(i,i.questions[3],True,'access source','receipt');deny=replace(grant,value=False)
    other=Receipt(i,i.questions[4],False,'access source','receipt')
    scenarios=((),(count,),(grant,),(deny,),(count,grant),(count,deny),(grant,other),(count,other))
    oldrels=relation(old,i,f.scope);newrels=relation(new,i,f.scope)
    # A grant of care also requires second under the admitted relation.
    assert oldrels[0].rows==newrels[0].rows
    ad=(*ad,count,grant,deny,other,*oldrels,*newrels)
    real=c103.read;counter=[]
    def tracked(*a,**k):counter.append(1);return real(*a,**k)
    c103.read=tracked
    try:
        times=[[],[]]
        for _ in range(3):
            calls.clear();counter.clear();t=time.perf_counter()
            a=tuple(old.read(study,i,admitted=ad,relations=oldrels,receipts=rs) for rs in scenarios)
            times[0].append(time.perf_counter()-t);oldn=len(counter);oldprep=len(calls)
            calls.clear();counter.clear();t=time.perf_counter()
            b=new.read_batch(study,i,admitted=ad,relations=newrels,receipt_sets=scenarios)
            times[1].append(time.perf_counter()-t);newn=len(counter);newprep=len(calls)
            assert tuple(map(semantic,a))==tuple(map(semantic,b))
            for r,rs in zip(b,scenarios):oracle(r,i,rs)
        assert oldn==len(scenarios) and newn==1
        assert b[6].state=='INCONSISTENT_JOINT_RELATIONS_OR_RECEIPTS'
        # Budget-limited scenarios retain result state and no invented result.
        for cap in ({'join_budget':1},{'check_budget':1},{'conditional_limits':{'schedule_budget':1}}):
            a=tuple(old.read(study,i,admitted=ad,relations=oldrels,receipts=rs,**cap) for rs in scenarios[:2])
            b=new.read_batch(study,i,admitted=ad,relations=newrels,receipt_sets=scenarios[:2],**cap)
            assert tuple(map(semantic,a))==tuple(map(semantic,b))
        bad=replace(grant,value=1)
        for rs,aa,cap in (((grant,),ad,0),((grant,),ad,True),((grant,deny),ad,1),((bad,),(*ad,bad),32),((grant,),tuple(x for x in ad if x is not grant),32)):
            try:new.read_batch(study,i,admitted=aa,relations=newrels,receipt_sets=(rs,),batch_budget=cap);raise AssertionError('invalid batch accepted')
            except new.RelationHold:pass
        # Change the live constitution after the first scenario's replay.
        prepmod=sys.modules['C75_PARTICIPATION_BRIDGE'];prep=prepmod._prepare
        changed=[]
        def change_scope(*args):
            p,pairs=prep(*args)
            if changed:return p,tuple((N(field=x.field,origins=('changed',)),m) for x,m in pairs)
            return p,pairs
        original_replay=new._replay
        def replay(*args):
            out=original_replay(*args);changed.append(True);return out
        prepmod._prepare=change_scope;new._replay=replay
        try:
            new.read_batch(study,i,admitted=ad,relations=newrels,receipt_sets=scenarios[:2]);raise AssertionError('changed live scope accepted')
        except new.RelationHold as e:assert 'scope' in str(e)
        finally:prepmod._prepare=prep;new._replay=original_replay
        # Revoke an earlier receipt after its result; final batch check must fail.
        mutable=list(ad)
        def revoke(*args):
            out=original_replay(*args)
            if grant in mutable:mutable.remove(grant)
            return out
        new._replay=revoke
        try:
            new.read_batch(study,i,admitted=mutable,relations=newrels,receipt_sets=((grant,),()));raise AssertionError('revoked prior receipt accepted')
        except new.RelationHold:pass
        finally:new._replay=original_replay
        # Historical origin records may carry structured, unhashable payloads.
        f2,study2,i2,ad2,_=fixture.prepare_fixture(fixture.new)
        p2=i2.base.base.comparison.prepared;pos2=i2.base.base.position
        origin=({'record':'generated historical origin'},)
        term=(((f2,None,None,origin),),{'boss'})
        pos2.terminal=term;p2.intent.joined=term
        sys.modules['C75_PARTICIPATION_BRIDGE']._prepare=lambda *a:(p2,((N(field=f2,origins=origin),next(x for x in ad2 if type(x) is fixture.Model)),))
        out=new.read_batch(study2,i2,admitted=ad2,receipt_sets=((),()))
        assert len(out)==2 and out[0]==out[1]
        print(f'8 scenarios x 3 trials; exact result parity and exhaustive oracle; 6 budget-result comparisons; 7 adverse input/live-change cases; structured origin parity')
        print(f'conditional constructions {oldn} -> {newn}; live prepare calls {oldprep} -> {newprep}')
        print(f'median repeated reads {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s')
    finally:c103.read=real

if __name__=='__main__':main()
