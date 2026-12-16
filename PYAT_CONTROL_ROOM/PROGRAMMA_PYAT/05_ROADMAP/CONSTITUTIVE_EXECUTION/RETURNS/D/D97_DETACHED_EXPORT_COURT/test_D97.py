"""Exact semantic detach/export excerpts; controlled owner record fields."""
from typing import Any, Mapping, Sequence, Iterable
from types import MappingProxyType
from collections import UserDict, UserList
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from enum import Enum
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
import hashlib, json

class Pre553IntegrityError(Exception):pass
@dataclass(frozen=True)
class ExactRef:
    kind:str;object_id:str;content_hash:str
    def as_dict(self):return dict(kind=self.kind,object_id=self.object_id,content_hash=self.content_hash)
@dataclass(frozen=True)
class AuthorityRef:
    authority_id:str;authority_version:str;authority_content_hash:str
    def as_dict(self):return dict(authority_id=self.authority_id,authority_version=self.authority_version,authority_content_hash=self.authority_content_hash)
class CanonicalSemanticObject:pass
class S(str):pass
class I(int):pass
class D(dict):pass
class L(list):pass
class T(tuple):pass
class E(Enum):A='x'
def _decimal_text(v):
    if not v.is_finite():raise Pre553IntegrityError('non-finite Decimal forbidden in semantic identity')
    t=format(v.normalize(),'f')
    if '.' in t:t=t.rstrip('0').rstrip('.')
    return t or '0'
P=Path(__file__).parent
exec((P/'frozen.py').read_text())
exec((P/'canonical.py').read_text())
def load(name):
    ns=dict(globals());exec((P/(name+'.py')).read_text(),ns)
    exec('class Record:\n'+(P/'methods.py').read_text(),ns)
    return ns['_detach_semantic_descendants'],ns['Record']
old,Old=load('pre');new,New=load('post')
r=Random(97)
atoms=(None,False,True,0,-1,10**25,'','é\n',S('sub'),I(3),Decimal('1.23'),Fraction(1,3),E.A,b'bytes',bytearray(b'x'))
def generate(depth):
    if depth==0 or r.randrange(4)==0:return r.choice(atoms)
    k=r.randrange(10)
    if k<4:
        v={r.choice(('z','a','é')):generate(depth-1) for _ in range(r.randrange(6))}
        return (v,MappingProxyType(v),D(v),UserDict(v))[k]
    v=[generate(depth-1) for _ in range(r.randrange(6))]
    return (v,tuple(v),_FrozenSemanticList(v),T(v),L(v),UserList(v))[k-4]
def shape(x):
    if type(x) is dict:return (dict,tuple((k,shape(v)) for k,v in x.items()))
    if type(x) in (list,tuple):return (type(x),tuple(map(shape,x)))
    return type(x),x

def records(n):
    out=[];a=AuthorityRef('authority','1','a'*64);d=ExactRef('Universe','universe','b'*64)
    for i in range(n):
        v={'respondent':str(i),'group':i//4,'eligible':True,'missing':False,'raw':None,'coordinates':['country','wave',i%3], 'response':{'value':str(i%5),'state':'known'},'routing':[{'id':j,'eligible':True} for j in range(4)],'weight':{'$exact_fraction':[i%7+1,3]}}
        f=_freeze_semantic_descendants(v)
        x,y=Old(),New()
        for o in (x,y):
            o.schema_id='RespondentEvent';o.schema_version='1.0.0';o.typed_state='GENERATED';o.authority_snapshot_refs=(a,);o.dependency_refs=(d,);o.producer_replay_locator_or_reference_root='fixture';o._semantic_fields=f;o.object_id='id'+str(i);o.content_hash='0'*64
        out.append((x,y))
    return out

def courts():
    for _ in range(3000):
        v=generate(4);a,b=old(v),new(v);assert shape(a)==shape(b)
    # Exact tuple versus list distinction, arbitrary mapping and sequence fallback.
    for v in ((),[],_FrozenSemanticList(()),{'x':(1,2),'y':_FrozenSemanticList((1,2))},MappingProxyType({'x':[1,2]}),UserDict({'x':UserList([1,2])})):
        assert shape(old(v))==shape(new(v))
    for x,y in records(500):
        a,b=x.as_dict(),y.as_dict();assert shape(a)==shape(b) and canonical_json(a)==canonical_json(b) and semantic_hash(a)==semantic_hash(b)
        b['semantic_fields']['routing'][0]['eligible']=False
        b['semantic_fields']['coordinates'].append('changed')
        assert shape(a)==shape(y.as_dict())
        assert y._semantic_fields['routing'][0]['eligible'] is True
    print('3000 nested shape/value comparisons; six explicit shape/fallback cases; 500 complete export/JSON/hash and mutation-isolation comparisons')

def bench():
    pairs=records(12000)
    for name,fn in [('export',lambda o:o.as_dict()),('export_hash',lambda o:semantic_hash(o.as_dict()))]:
        times=[[],[]]
        for _ in range(3):
            for i in range(2):
                start=perf_counter();res=tuple(fn(p[i]) for p in pairs);times[i].append(perf_counter()-start)
                if i==0:expected=res
                else:assert expected==res
        print(f'12000 complete record {name} operations, 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')
if __name__=='__main__':courts();bench()
