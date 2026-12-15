"""Actual pure owner bag extraction + finite exhaustive reference; not Z3 owner runtime."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations,product,combinations_with_replacement
from math import prod
from pathlib import Path
from time import perf_counter
from types import ModuleType
import importlib.util,sys,pytest

P=Path(__file__).parent
@dataclass(frozen=True)
class Basis:
    target:str;time:str;measure:str;alignment:str;frame:tuple|None=None
@dataclass(frozen=True)
class Event:
    axes:tuple;cells:frozenset
def match(**values):return Event(tuple(values),frozenset([tuple(values.values())]))
@dataclass(frozen=True)
class Bound:
    basis:Basis;source:str;event:Event;lo:F;hi:F;given:Event=match()
@dataclass(frozen=True)
class Range:
    lower:F|None;upper:F|None;may_be_undefined:bool;witnesses:tuple;cells:int;sources:tuple
class Held(RuntimeError):pass
class Inconsistent(ValueError):pass

def no_solver(*args,**kw):raise AssertionError('unexpected solver')
@pytest.fixture
def batch(monkeypatch):
    fam=ModuleType('mastra.families')
    ns=dict(combinations=combinations,prod=prod)
    exec(compile((P/'bags_preimage.py').read_text(),'bags_preimage.py','exec'),ns)
    for name in ('Basis','Event','Bound','Range','Held','Inconsistent','match'):
        setattr(fam,name,globals()[name])
    fam.identify=no_solver;fam.bags=ns['bags']
    mastra=ModuleType('mastra');mastra.families=fam
    monkeypatch.setitem(sys.modules,'mastra',mastra);monkeypatch.setitem(sys.modules,'mastra.families',fam)
    spec=importlib.util.spec_from_file_location('mastra.event_batch',P/'event_batch.py');m=importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules,spec.name,m);spec.loader.exec_module(m);return m

def tables_for(axes,n):
    cells=tuple(product('01',repeat=len(axes)))
    for samples in combinations_with_replacement(cells,n):
        yield {c:samples.count(c) for c in cells}

def canonical(rows):return tuple(sorted((k,v) for k,v in rows.items() if v))

def project(rows,axes,keep):
    result=defaultdict(int)
    for cell,n in rows.items():
        result[tuple(cell[axes.index(a)] for a in keep)]+=n
    return dict(result)

def test_exhaustive_integer_acyclic_compatibility(batch):
    domains=dict.fromkeys('abc',('0','1'));ab=tuple('ab');bc=tuple('bc');abc=tuple('abc')
    possible={(canonical(project(l,abc,ab)),canonical(project(l,abc,bc))) for l in tables_for(abc,3)}
    seen=0
    for l,r in product(tables_for(ab,3),tables_for(bc,3)):
        want=(canonical(l),canonical(r)) in possible
        try:got=batch._covered_family(domains,{('left',ab):l,('right',bc):r})
        except Inconsistent:got=False
        assert got==want;seen+=1
    assert seen==400
    print('acyclic pairs checked',seen,'feasible',len(possible))

def test_cycles_fall_back_and_redundant_scope_conflict(batch):
    domains=dict.fromkeys('abc',('0','1'));ab=tuple('ab');bc=tuple('bc');ac=tuple('ac')
    same={('0','0'):1,('1','1'):1};different={('0','1'):1,('1','0'):1}
    assert batch._covered_family(domains,{('ab',ab):same,('bc',bc):same,('ac',ac):different}) is False
    with pytest.raises(Inconsistent):
        batch._covered_family(domains,{('ab',ab):same,('bc',bc):same,('other-ab',ab):different})


class Study:
    def __init__(self,tables,n):
        self.domains={a:('0','1') for _,axes in tables for a in axes}
        self.basis=Basis('target','time','RAW','alignment',('frame',n));self.reads=0
        self.bounds=tuple(Bound(self.basis,source,Event(axes,frozenset((cell,))),F(k,n),F(k,n))
            for (source,axes),rows in tables.items() for cell,k in rows.items())
    def evidence(self):self.reads+=1;return self.basis,self.domains,self.bounds


def test_chain_direct_no_solver_missing_scope_still_solver(batch,monkeypatch):
    axes=tuple(f'x{i:02d}' for i in range(32));same={('0','0'):2,('1','1'):2}
    tables={(f'pair{i}',(a,b)):same for i,(a,b) in enumerate(zip(axes,axes[1:]))}
    s=Study(tables,4);queries=[batch.Query(match(**{a:'1'}),match(**{b:'1'})) for a,b in zip(axes,axes[1:])]
    t=perf_counter();out=batch.answer_many(s,queries);elapsed=perf_counter()-t
    assert all(a.observation[1:]==(2,2) for a in out) and s.reads==2
    print('chain direct scopes',len(queries),'elapsed',elapsed,'solver calls',0)
    calls=[]
    def solve(*a,**kw):calls.append(a);return Range(F(1),F(1),False,(),100,('solver',))
    monkeypatch.setattr(batch,'identify',solve)
    missing=batch.Query(match(**{axes[0]:'1'}),match(**{axes[-1]:'1'}))
    result=batch.answer_many(s,[missing])[0]
    assert result.route=='COMPATIBLE_LAW_ONLY' and result.observation is None and len(calls)==1


def test_disconnected_and_reordered_cells(batch):
    d=dict.fromkeys('abcd',('0','1'));one={('0','1'):2,('1','0'):1}
    assert batch._covered_family(d,{('ab',('a','b')):one,('dc',('d','c')):one})
    assert batch._covered_family(dict.fromkeys('abc',('0','1')),{('ba',('b','a')):one,('bc',('b','c')):{('0','0'):2,('1','1'):1}})
