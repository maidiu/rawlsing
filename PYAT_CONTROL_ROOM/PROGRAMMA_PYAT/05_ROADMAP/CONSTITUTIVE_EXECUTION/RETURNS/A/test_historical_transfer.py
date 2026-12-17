"""Controlled owner doubles: test exact historical discriminator and routing."""
from dataclasses import dataclass, replace
from itertools import combinations
from types import SimpleNamespace as N, ModuleType
import sys
import pytest
from historical_transfer import condition_history


class Held(ValueError): pass


@dataclass(frozen=True)
class Record:
    scope: tuple
    through: int
    decisions: tuple
    source: str


@dataclass(frozen=True)
class Model:
    scope: tuple
    basis: str
    name: str


class Study:
    calls=0
    def evidence(self): return ('basis','domains','laws')


class Field:
    scope=('district','edition',2,'root')
    prefix=None
    def prefixes(self,record,*,admitted,budget):
        assert record in admitted
        if budget<3: raise Held('incomplete prefixes')
        return tuple(N(scope=(*self.scope[:3],str(i)),prefix=N(record=record,occurred=frozenset(x)))
                     for i,x in enumerate([('known',),('known','shift'),('known','shift','extra')]))


@pytest.fixture
def setup(monkeypatch):
    s,f=Study(),Field()
    record=Record(f.scope,2,(('known',True),),'dated')
    rivals=tuple(N(predictors=(name,),narrow=Model(f.scope,'basis',name),broad=Model(f.scope,'basis',name),
                   unseen=N(cells=frozenset())) for name in ('survivor','refuted'))
    tests=((N(conclusion='ALL_COHORTS'),)*2,(N(conclusion='IMPOSSIBLE'),)*2)
    root=N(rounds=(N(discovery=N(record=record,rivals=rivals),tests=tests),))
    calls=[]
    def reach(study,world,model,demands,*,minimum,record,admitted,budget):
        assert record.scope==world.scope==model.scope and record in admitted
        assert not demands and minimum==0 and model.name=='survivor'
        calls.append(world.scope)
        return N(conclusion={'0':'ALL_COHORTS','1':'DEPENDS_ON_COHORT','2':'IMPOSSIBLE'}[world.scope[-1]])
    def hits(edges,budget):
        # Independent tiny enumerator, not the actual MASTRA hitting-set owner.
        if budget==1: return None
        values=sorted(set().union(*edges)); out=[]
        for n in range(len(values)+1):
            for x in combinations(values,n):
                x=frozenset(x)
                if all(x&e for e in edges) and not any(y<=x for y in out): out.append(x)
        return tuple(out)
    fam,field,part=ModuleType('mastra.families'),ModuleType('mastra.field'),ModuleType('mastra.participation')
    fam.Held,field.Record,field.minimal_hits,part.reach=Held,Record,hits,reach
    for name,mod in [('mastra',ModuleType('mastra')),('mastra.families',fam),('mastra.field',field),('mastra.participation',part)]:
        monkeypatch.setitem(sys.modules,name,mod)
    snapshot=(s.evidence(),s.calls)
    def read(**kw): return condition_history(s,f,record,root,admitted=(record,),root_snapshot=snapshot,**kw)
    return s,f,record,root,part,calls,read


def test_material_observation_distinguishes_two_different_claims(setup):
    *_,calls,read=setup
    r=read()
    assert r.executed_reach==len(calls)==3
    assert [h.endpoints[0][0].conclusion for h in r.histories]==['ALL_COHORTS','DEPENDS_ON_COHORT','IMPOSSIBLE']
    assert all(h.endpoints[1][0].grade=='INHERITED_ROOT_IMPOSSIBILITY' for h in r.histories)
    ds={d.distinction:d.observation_sets for d in r.discriminants}
    assert ds=={'POSSIBLE_VS_IMPOSSIBLE':(frozenset({'extra'}),),
                'ALL_COHORTS_VS_NOT_ALL':(frozenset({'shift'}),)}
    assert r.next_operation=='OFFER_INDEPENDENT_DATED_MATERIAL_OBSERVATION'


def test_incomplete_search_not_impossibility(setup):
    *_,calls,read=setup
    with pytest.raises(Held,match='test budget'): read(max_tests=2)
    assert not calls
    with pytest.raises(Held,match='incomplete'): read(world_budget=2)
    r=read(hit_budget=1)
    assert r.next_operation=='RETAIN_DISCRIMINANT_SEARCH_HOLD'
    assert all(x.observation_sets is None for x in r.discriminants)


def test_root_impossibility_reopens_model_without_more_reach(setup):
    s,f,record,root,part,calls,read=setup
    root.rounds[0].tests=((N(conclusion='IMPOSSIBLE'),)*2,)*2
    r=read()
    assert not calls and r.executed_reach==0 and not r.discriminants
    assert r.next_operation.startswith('REOPEN_ANALOGY')


def test_widening_and_changed_evidence_refuse(setup,monkeypatch):
    s,f,record,root,part,calls,read=setup
    original=root.rounds[0].tests
    root.rounds[0].tests=((N(conclusion='DEPENDS_ON_COHORT'),)*2,original[1])
    with pytest.raises(Held,match='widened'): read()
    root.rounds[0].tests=original
    reads=iter((s.evidence(),('basis','domains','changed')))
    monkeypatch.setattr(s,'evidence',lambda:next(reads))
    with pytest.raises(Held,match='evidence changed'): read()


def test_stale_root_and_missing_child_witness_refuse(setup,monkeypatch):
    s,f,record,root,part,calls,read=setup
    monkeypatch.setattr(s,'evidence',lambda:('basis','domains','new panel'))
    with pytest.raises(Held,match='stale root'): read()
    monkeypatch.setattr(s,'evidence',lambda:('basis','domains','laws'))
    monkeypatch.setattr(part,'reach',lambda *a,**kw:N(conclusion='IMPOSSIBLE'))
    with pytest.raises(Held,match='root witness lost'): read()
