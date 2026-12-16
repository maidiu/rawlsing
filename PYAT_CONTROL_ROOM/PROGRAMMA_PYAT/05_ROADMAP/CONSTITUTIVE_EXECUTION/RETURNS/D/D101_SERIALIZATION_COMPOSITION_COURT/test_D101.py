"""Factorial D94/D96 composition, exact hash property with controlled carriers."""
from dataclasses import replace
from fractions import Fraction as F
from types import MappingProxyType
from pathlib import Path
from statistics import median
from time import perf_counter
import gc
import test_D96 as t

P=Path(__file__).parent
NAMES=('incumbent','D94','D96','D94+D96')

def variant(canon,projection):
    ns=dict(vars(t))
    exec((P/canon).read_text(),ns)
    exec((P/projection).read_text(),ns)
    exec('class HashProperty:\n'+(P/'property.py').read_text(),ns)
    return ns,ns['HashProperty'].cache_identity.fget

variants=tuple(variant(c,p) for c,p in (('canonical.py','pre.py'),('canonical_D94.py','pre.py'),('canonical.py','post.py'),('canonical_D94.py','post.py')))

def compare(p):
    values=tuple(t.result(fn,p) for _,fn in variants)
    assert all(v==values[0] for v in values),values
    if values[0][0]=='ok':
        expected=t.semantic_hash({'contract':t.CONTRACT_ID,'projection':t.old['_cache_projection_preimage'](p)})
        assert values[0][1]==expected
    return values[0]

def court():
    for _ in range(1800):
        v=t.generate(4);values=[]
        for ns,_ in variants:
            x=ns['_cache_projection_preimage'](v)
            values.append((t.result(ns['canonical_json'],x),t.result(ns['semantic_hash'],x)))
        assert all(x==values[0] for x in values)
    for i in range(600):
        rows=tuple(t.generate(3) for _ in range(3))
        routes=t._PackedRoutingFacts([b'{"a":1}',b'{"z":false}']) if i%2==0 else rows
        p=t.Projection(t.ref,rows,tuple(t.generate(2) for _ in range(3)),routes,t.TypedAbsence('held'),(t.generate(3),),t.generate(3))
        compare(p)
    p=t.Projection(t.ref,(t.Rule(0,t.ref,{'meaning':'original'}),),(t.Rule(0,t.ref,{'row':0}),),t._PackedRoutingFacts([b'{"a":1}']),t.TypedAbsence('unknown'),(t.Rule(0,t.auth,{'weight':F(1,3)}),),{'protocol':'old'})
    initial=compare(p)[1]
    for field,v in [('respondents',(t.Rule(0,t.ref,{'meaning':'new'}),)),('row_bindings',(t.Rule(0,t.ref,{'row':1}),)),('routing',t._PackedRoutingFacts([b'{"a":2}'])),('source_relations',t.TypedAbsence('held')),('weight_slots',(t.Rule(0,t.auth,{'weight':F(2,3)}),)),('replay',{'protocol':'new'})]:
        assert compare(replace(p,**{field:v}))[1]!=initial
    for v in (float('nan'),1.5,b'bytes',{1:False},t.Decimal('NaN'),object()):assert compare(replace(p,replay=v))[0]=='error'
    d={'z':[{'x':1}]};q=replace(p,replay=d);before=compare(q);d['z'][0]['x']=2;assert compare(q)!=before
    print('1800 nested preimage/bytes/hash four-way comparisons; 600 complete projection hashes with independent full-document oracle; 6 changed-rule/6 invalid and mutable reentry controls')

def fixture(packed):
    out=[]
    for batch in range(8):
        rows=tuple(t.Rule(i,t.ref,MappingProxyType({'respondent':str(i),'state':'known','source':'generated','eligible':True,'missing':False,'raw':None,'coordinates':('country','wave','α'),'weight':F(i%7+1,3)})) for i in range(512))
        routing=t._PackedRoutingFacts([b'{"a":1,"b":false}']*512) if packed else tuple(t.Rule(i,t.ref,{'kind':'routing','eligible':i%2==0,'condition':(str(i%3),'wave'),'warrant':'generated'}) for i in range(512))
        out.append(t.Projection(t.ref,rows,tuple(t.Rule(i,t.ref,{'ordinal':i,'slot':'q','response':str(i%4)}) for i in range(512)),routing,t.TypedAbsence('not supplied'),rows[:64],{'batch':batch,'authority':t.auth}))
    return tuple(out)

def bench(packed):
    ps=fixture(packed);expected=tuple(variants[0][1](p) for p in ps);times=[[] for _ in variants]
    # Eight balanced rounds: every configuration occurs twice in every
    # position; cyclic order and reversed cycle balance immediate neighbors.
    orders=tuple(tuple((i+j)%4 for j in range(4)) for i in range(4))
    orders=(*orders,*(o[::-1] for o in orders))
    for order in orders:
        for i in order:
            gc.collect();start=perf_counter();values=tuple(variants[i][1](p) for p in ps);times[i].append(perf_counter()-start)
            assert values==expected;del values
    print(f'8 complete {"packed" if packed else "ordinary"} projection hashes, 8 balanced trials medians '+', '.join(f'{n}={median(v):.6f}s' for n,v in zip(NAMES,times))+f'; raw {times}')

if __name__=='__main__':court();bench(True);bench(False)
