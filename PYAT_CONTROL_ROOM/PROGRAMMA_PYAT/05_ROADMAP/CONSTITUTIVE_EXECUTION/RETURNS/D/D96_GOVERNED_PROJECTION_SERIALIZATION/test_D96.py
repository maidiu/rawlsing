"""Exact projection preimage and hash property; controlled record carriers."""
from dataclasses import dataclass, fields, is_dataclass, replace
from typing import Any, Mapping, Sequence, Iterable
from types import MappingProxyType
from collections import UserDict, UserList
from decimal import Decimal
from fractions import Fraction
from enum import Enum
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
import hashlib, json

class Pre553IntegrityError(Exception):pass
class _FrozenSemanticList(tuple):pass
@dataclass(frozen=True)
class ExactRef:
    kind:str;object_id:str;content_hash:str
    def as_dict(self):return dict(kind=self.kind,object_id=self.object_id,content_hash=self.content_hash)
@dataclass(frozen=True)
class AuthorityRef:
    authority_id:str;authority_version:str;authority_content_hash:str
    def as_dict(self):return dict(authority_id=self.authority_id,authority_version=self.authority_version,authority_content_hash=self.authority_content_hash)
@dataclass(frozen=True)
class TypedAbsence:
    reason:str
    def as_dict(self):return {'typed_absence':self.reason}
class CanonicalSemanticObject:
    def __init__(self,ref,body):self.ref=ref;self.body=body
    def as_dict(self):return {'ref':self.ref.as_dict(),'body':self.body}
class _PackedRoutingFacts:
    def __init__(self,rows):self.rows=tuple(rows)
    def canonical_rows(self):return iter(self.rows)
class Custom:
    def __init__(self,value):self.value=value
    def as_dict(self):return {'custom':self.value}
class Text(str):pass
class Int(int):pass
class D(dict):pass
class L(list):pass
class E(Enum):A='x'

def _decimal_text(value):
    if not value.is_finite():raise Pre553IntegrityError('non-finite Decimal forbidden in semantic identity')
    text=format(value.normalize(),'f')
    if '.' in text:text=text.rstrip('0').rstrip('.')
    return text or '0'

CONTRACT_ID='PRE553_SOURCE_BACKED_C11_FACADE@1.0.0'
P=Path(__file__).parent
exec((P/'canonical.py').read_text())
@dataclass(frozen=True)
class Rule:
    row:int
    key:object
    material:object
@dataclass(frozen=True)
class Projection:
    projection_identity_ref:object
    respondents:object
    row_bindings:object
    routing:object
    source_relations:object
    weight_slots:object
    replay:object
    source_artifact_id:object='source'
    replay_protocol_version:object='1'

def load(name):
    ns=dict(globals())
    exec((P/(name+'.py')).read_text(),ns)
    exec('class HashProperty:\n'+(P/'property.py').read_text(),ns)
    return ns,ns['HashProperty'].cache_identity.fget
old,oh=load('pre');new,nh=load('post')
R=Random(96)
ref=ExactRef('kind','id','0'*64);auth=AuthorityRef('auth','1','1'*64)
atoms=(None,True,False,-1,0,10**30,'','α\n\x00',Text('sub'),Int(4),Decimal('1.250'),Fraction(7,3),E.A,ref,auth,TypedAbsence('unknown'),Custom('value'),CanonicalSemanticObject(ref,{'a':[True,1]}))
def generate(depth):
    if depth==0 or R.randrange(3)==0:return R.choice(atoms)
    k=R.randrange(10)
    if k<4:
        d={R.choice(('z','a','α',Text('sub'))):generate(depth-1) for _ in range(R.randrange(5))}
        return (d,MappingProxyType(d),D(d),UserDict(d))[k]
    if k<8:
        seq=[generate(depth-1) for _ in range(R.randrange(5))]
        return (seq,tuple(seq),L(seq),UserList(seq))[k-4]
    if k==8:return Rule(R.randrange(10),ref,generate(depth-1))
    return Custom('exact')
def result(fn,*args):
    try:return ('ok',fn(*args))
    except Exception as e:return ('error',type(e).__name__,str(e))
def compare(p):
    a=result(oh,p);b=result(nh,p);assert a==b,(a,b)
    if a[0]=='ok':
        assert a[1]==semantic_hash({'contract':CONTRACT_ID,'projection':old['_cache_projection_preimage'](p)})
    return a

def courts():
    for _ in range(1800):
        v=generate(4);a=old['_cache_projection_preimage'](v);b=new['_cache_projection_preimage'](v)
        assert result(canonical_json,a)==result(canonical_json,b)
        assert result(semantic_hash,a)==result(semantic_hash,b)
        if isinstance(a,dict):assert list(a)==list(b)
    for _ in range(400):
        p=Projection(ref,tuple(generate(3) for _ in range(4)),tuple(generate(2) for _ in range(3)),
          _PackedRoutingFacts([b'{"a":1}',b'{"z":false}']),TypedAbsence('not observed'),(generate(3),),generate(3))
        compare(p)
    p=Projection(ref,(Rule(0,ref,{'meaning':'original'}),),(Rule(0,ref,{'row':0}),),_PackedRoutingFacts([b'{"a":1}']),TypedAbsence('unknown'),(Rule(0,auth,{'weight':Fraction(1,3)}),),{'protocol':'old'})
    initial=compare(p)[1]
    for field,value in [('respondents',(Rule(0,ref,{'meaning':'revised'}),)),('row_bindings',(Rule(0,ref,{'row':1}),)),('routing',_PackedRoutingFacts([b'{"a":2}'])),('source_relations',TypedAbsence('held')),('weight_slots',(Rule(0,auth,{'weight':Fraction(2,3)}),)),('replay',{'protocol':'new'})]:
        assert compare(replace(p,**{field:value}))[1]!=initial
    for value in (float('nan'),1.5,b'bytes',{1:False},Decimal('NaN'),object()):
        assert compare(replace(p,replay=value))[0]=='error'
    # Caller-owned mutable material is freshly read, not cached by nominal ref.
    d={'z':[{'x':1}]};q=replace(p,replay=d);before=compare(q);d['z'][0]['x']=2;assert compare(q)!=before
    detached=new['_cache_projection_preimage'](d);detached['z'][0]['x']=3;assert d['z'][0]['x']==2
    print('1800 exact nested preimage/JSON/hash cases; 400 whole projection hash comparisons and independent full-document oracle; six changed-rule, six invalid, mutable reentry and detached export controls')

def workload():
    projections=[]
    for batch in range(16):
        rows=tuple(Rule(i,ref,MappingProxyType({'respondent':str(i),'state':'known','source':'generated','eligible':True,'missing':False,'raw':None,'coordinates':('country','wave','α'), 'weight':Fraction(i%7+1,3)})) for i in range(512))
        p=Projection(ref,rows,tuple(Rule(i,ref,{'ordinal':i,'slot':'q','response':str(i%4)}) for i in range(512)),_PackedRoutingFacts([b'{"a":1,"b":false}']*512),TypedAbsence('not supplied'),rows[:64],{'batch':batch,'authority':auth})
        projections.append(p)
    times=[[],[]]
    for trial in range(3):
        for j,fn in enumerate((oh,nh)):
            start=perf_counter();hashes=tuple(fn(p) for p in projections);times[j].append(perf_counter()-start)
            if j==0:expected=hashes
            else:assert hashes==expected
    print(f'16 generated full projection hashes, 17408 rule records plus packed routing, 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')
if __name__=='__main__':courts();workload()
