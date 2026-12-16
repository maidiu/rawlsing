"""Exact canonicalization excerpt differential, controlled caller workload."""
from typing import Any, Mapping, Sequence, Iterable
from types import MappingProxyType
from dataclasses import dataclass
from decimal import Decimal, localcontext
from enum import Enum, IntEnum
from fractions import Fraction
from collections import UserDict, UserList
from pathlib import Path
from random import Random
from time import perf_counter
from statistics import median
import hashlib, json

class Pre553IntegrityError(Exception):pass
class _FrozenSemanticList(tuple):pass
@dataclass(frozen=True)
class ExactRef:
    kind:str;object_id:str;content_hash:str
    def as_dict(self):return {'kind':self.kind,'object_id':self.object_id,'content_hash':self.content_hash}
@dataclass(frozen=True)
class AuthorityRef:
    authority_id:str;authority_version:str;authority_content_hash:str
    def as_dict(self):return {'authority_id':self.authority_id,'authority_version':self.authority_version,'authority_content_hash':self.authority_content_hash}
class CanonicalSemanticObject:
    def __init__(self,ref):self.ref=ref

def _decimal_text(value: Decimal) -> str:
    if not value.is_finite():
        raise Pre553IntegrityError("non-finite Decimal forbidden in semantic identity")
    normalized = value.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"

def load(name):
    ns=dict(globals());exec(Path(__file__).with_name(name+'.py').read_text(),ns);return ns
old,new=load('pre'),load('post')
class E(Enum):A='alpha';B=(1,2)
class I(IntEnum):A=1
class S(str):pass
class N(int):pass
class D(dict):pass
class L(list):pass

atoms=(None,True,False,0,-9,10**40,'','α\u0000\n','𐀀',S('sub'),N(3),I.A,E.A,E.B,Decimal('123.4500'),Decimal('-0'),Fraction(-17,3),ExactRef('k','id','0'*64),AuthorityRef('a','1','1'*64),CanonicalSemanticObject(ExactRef('k','id','2'*64)))
def generate(r,depth):
    if depth==0 or r.randrange(4)==0:return r.choice(atoms)
    k=r.randrange(8)
    if k<4:
        d={r.choice(('z','a','é','10','2',S('s'))):generate(r,depth-1) for _ in range(r.randrange(6))}
        return (d,MappingProxyType(d),UserDict(d),D(d))[k]
    vals=[generate(r,depth-1) for _ in range(r.randrange(7))]
    return (vals,tuple(vals),_FrozenSemanticList(vals),UserList(vals))[k-4]

def call(ns,fn,v):
    try:return ('ok',ns[fn](v))
    except Exception as e:return ('error',type(e).__name__,str(e))
def check(v):
    for fn in ('canonicalize','canonical_json','semantic_hash'):
        a=call(old,fn,v);b=call(new,fn,v);assert a==b,(fn,a,b,v)
        if fn=='canonicalize' and a[0]=='ok' and isinstance(a[1],dict):assert list(a[1])==list(b[1])

r=Random(94)
for _ in range(3000):check(generate(r,4))
for v in (float('nan'),float('inf'),1.5,Decimal('NaN'),Decimal('Infinity'),b'bytes',bytearray(b'a'),object(),{1:'x'},{'bad':float('nan'),2:0},[{'z':Decimal('NaN')}],{1,2,3},frozenset(('z','a')),{'s':{Fraction(1,2),Fraction(3,2)}},L([1,2,3])):check(v)
for _ in range(300):
    vs=[generate(r,3) for _ in range(5)];assert call(old,'canonical_set',vs)==call(new,'canonical_set',vs)
# Canonicalized material must not alias mutable containers.
v={'z':[{'x':1}], 'a':MappingProxyType({'q':[2]})}
a=new['canonicalize'](v);a['z'][0]['x']=9;a['a']['q'].append(4);assert v['z'][0]['x']==1 and v['a']['q']==[2]
# Decimal context is not cached.
for precision in (3,8,28):
    with localcontext() as c:c.prec=precision;check({'v':Decimal('1.234567890123456789')})
print('3000 nested material x 3 exact results; 300 canonical sets; 15 adverse/mixed cases; detachment and Decimal context parity')

# Generated semantic records inspired by the profiled source projection calls.
records=[]
for i in range(12000):
    records.append({'schema_id':'RespondentEvent','schema_version':'1.0.0','typed_state':'RETAINED',
       'authority_snapshot_refs':[{'authority_id':'generated','authority_version':'1','authority_content_hash':'1'*64}],
       'dependency_refs':[{'kind':'EmpiricalUniverse','object_id':'source','content_hash':'0'*64}],
       'semantic_fields':{'role':'EVENT','respondent':str(i),'event_group_id':i//4,'raw_response_value':str(i%5),
           'state':{'code':'qualified','missing':False,'raw':None},'routing':[{'id':j,'eligible':True} for j in range(3)],
           'weight':{'$exact_fraction':[i%7+1,3]},'text':'évidence'}, 'producer_replay_locator_or_reference_root':'fixture'})
for fn in ('canonical_json','semantic_hash'):
    times=[[],[]]
    for trial in range(3):
        for i,ns in enumerate((old,new)):
            start=perf_counter();result=[ns[fn](x) for x in records];times[i].append(perf_counter()-start)
            if i==0:expected=result
            else:assert expected==result
    print(f'12000 generated semantic records {fn}, 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')
