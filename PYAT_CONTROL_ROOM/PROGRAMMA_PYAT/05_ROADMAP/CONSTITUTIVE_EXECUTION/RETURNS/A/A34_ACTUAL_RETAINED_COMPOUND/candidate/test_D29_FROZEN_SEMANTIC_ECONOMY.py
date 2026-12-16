"""Differential court against exact preimage; actual owner, no scientific/source grants."""
import hashlib, importlib.util, json, os, statistics, sys, time
from collections import UserDict
from collections.abc import Sequence
from decimal import Decimal
from enum import Enum, IntEnum
from fractions import Fraction
from pathlib import Path
from types import MappingProxyType
import pytest
from rawlsing_next import pre553_empirical_objects as current
from test_D27_I07_SCOPE_ECONOMY import fixture

EXPECTED_PREIMAGE='87a030bf075d1ebd250d916021df4e1ed0557053'

class PlainEnum(Enum):
    TUPLE=('é', 2)
class IntKind(IntEnum):
    ONE=1
class DictSubclass(dict):
    pass
class ListSubclass(list):
    pass
class TupleSubclass(tuple):
    pass
class MySequence(Sequence):
    def __init__(self, xs): self.xs=xs
    def __len__(self): return len(self.xs)
    def __getitem__(self,i): return self.xs[i]

@pytest.fixture(scope='module')
def prior():
    path=Path(os.environ['D29_PREIMAGE']); b=path.read_bytes()
    assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==EXPECTED_PREIMAGE
    spec=importlib.util.spec_from_file_location('d29_exact_preimage',path)
    m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m)
    return m

def specimen(m,kind):
    raw={'z':[{"é": [Decimal('1.250'), Fraction(-3,7), None,True,IntKind.ONE]},(3,4)], 'a':{'y':2,'x':1}}
    if kind=='ordinary': return raw
    if kind=='proxy': return MappingProxyType(raw)
    if kind=='frozen': return m._freeze_semantic_descendants(m.canonicalize(raw))
    if kind=='marked': return m._FrozenSemanticList([MappingProxyType({'x':(1,2)}),Decimal('0.125')])
    if kind=='custom': return UserDict({'d':DictSubclass({'a':1}), 'l':ListSubclass([PlainEnum.TUPLE]), 't':TupleSubclass([3]),'s':MySequence([Fraction(2,9)])})
    if kind=='unordered': return {Fraction(2,3),Decimal('1.05'),'é',3}
    if kind=='refs': return [m.ExactRef('EXACT','id','a'*64),m.AuthorityRef('auth','1','b'*64)]
    if kind=='null': return None
    if kind=='float': return [MappingProxyType({'y':float('nan')})]
    if kind=='badkeys': return MappingProxyType({1:'x'})
    if kind=='bytes': return {'x':b'abc'}
    if kind=='decimal': return Decimal('Infinity')
    raise AssertionError(kind)

def outcome(m,v):
    try: return ('ok',m.canonical_json(v),m.semantic_hash(v))
    except Exception as e: return ('error',type(e).__name__,str(e))

def structure(v):
    if isinstance(v,MappingProxyType): return ('proxy', [(k,structure(x)) for k,x in v.items()])
    if isinstance(v,dict): return ('dict', [(k,structure(x)) for k,x in v.items()])
    if type(v).__name__=='_FrozenSemanticList': return ('marker',[structure(x) for x in v])
    if isinstance(v,tuple): return ('tuple',[structure(x) for x in v])
    if isinstance(v,list): return ('list',[structure(x) for x in v])
    if isinstance(v,MySequence): return ('MySequence',[structure(x) for x in v])
    return (type(v).__name__,repr(v))

@pytest.mark.parametrize('kind',['ordinary','proxy','frozen','marked','custom','unordered','refs','null','float','badkeys','bytes','decimal'])
def test_canonical_bytes_and_errors(prior,kind):
    assert outcome(prior,specimen(prior,kind))==outcome(current,specimen(current,kind))

@pytest.mark.parametrize('kind',['ordinary','proxy','frozen','marked','custom','null'])
def test_frozen_and_detached_shape(prior,kind):
    def shapes(m):
        x=specimen(m,kind); frozen=m._freeze_semantic_descendants(x)
        return structure(frozen),structure(m._detach_semantic_descendants(frozen)),structure(m._detach_semantic_descendants(x))
    assert shapes(prior)==shapes(current)

def test_actual_objects_and_live_refusal(prior):
    snap,rel,resolver,query,_=fixture(35,8)
    for value in (snap,rel):
        p=value.semantic_projection(); oldtype=getattr(prior,type(value).__name__)
        old=oldtype(**{k:v for k,v in p.items() if k!='semantic_fields'},**p['semantic_fields'])
        assert old.object_id==value.object_id and old.content_hash==value.content_hash
        assert old.as_dict()==value.as_dict()
        assert prior.canonical_json(old.semantic_projection())==current.canonical_json(p)
        assert prior.semantic_hash(old.semantic_projection())==value.content_hash
    result=resolver.require(**query); assert result.authorized
    detached=snap.as_dict(); detached['semantic_fields']['scope_envelope']['predicate_or_risk_set_refs'][0]['questions'][0]['code'].append(99)
    assert current.semantic_hash(snap.semantic_projection())==snap.content_hash
    assert resolver.require(**query)==result
    from rawlsing_next.pre553_empirical_authority import AuthorityRegistry,Pre553AuthorityError
    from rawlsing_next.pre553_source_relations import SourceRelationAuthorizationError
    resolver._registry=AuthorityRegistry(())
    with pytest.raises((Pre553AuthorityError,SourceRelationAuthorizationError)): resolver.require(**query)

def test_frozen_dispatch_work(prior,monkeypatch):
    def count(m):
        data=specimen(m,'frozen'); calls=[]
        def track(v,t):
            if t in (m.Mapping,m.Sequence): calls.append(t)
            return isinstance(v,t)
        with monkeypatch.context() as patch:
            patch.setattr(m,'isinstance',track,raising=False)
            m.canonical_json(data); m._detach_semantic_descendants(data); m._freeze_semantic_descendants(m.canonicalize(data))
        return len(calls)
    old,new=count(prior),count(current)
    print('frozen Mapping/Sequence dispatch',old,'->',new)
    # The IntEnum subclass deliberately stays on generic dispatch.
    assert (old,new)==(56,3)

def benchmark():
    results=[]
    for width,n,calls in [(35,8,100),(128,2,40)]:
        snap,rel,rr,q,_=fixture(width,n); result=rr.require(**q)
        # Consume the actual resolver plus immutable semantic owner read/export operations.
        frozen=snap.semantic_fields; key=current.canonical_json(frozen)
        assert current.semantic_hash(snap.semantic_projection())==snap.content_hash
        for label,count,work in [('resolver',calls,lambda:rr.require(**q)==result),('frozen_serialization',calls,lambda:current.canonical_json(frozen)==key),('snapshot_projection',calls,lambda:current.semantic_hash(snap.semantic_projection())==snap.content_hash)]:
            times=[]
            for _ in range(3):
                t=time.perf_counter()
                for i in range(count): assert work()
                times.append(time.perf_counter()-t)
            results.append({'width':width,'sources':n,'operation':label,'calls':count,'seconds':times,'median':statistics.median(times),'authority_hash':snap.content_hash,'relation_hash':rel.content_hash,'replay_identity':result.replay_identity,'frozen_json_sha256':hashlib.sha256(key.encode()).hexdigest()})
    print(json.dumps(results,indent=2))

if __name__=='__main__': benchmark()
