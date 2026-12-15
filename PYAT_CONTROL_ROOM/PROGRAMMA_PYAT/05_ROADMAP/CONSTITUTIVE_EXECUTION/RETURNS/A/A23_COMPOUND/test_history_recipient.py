"""Contract tests: only the incumbent Field/Study/recipient are test doubles."""
from dataclasses import dataclass, replace
from types import SimpleNamespace as N, ModuleType
import sys
import pytest
from exposure import Exposure
from history_recipient import read_history


class Held(ValueError):
    pass


@dataclass(frozen=True)
class Situated:
    role: str
    history_scope: tuple
    source_query: str
    crosswalk: str
    position: tuple
    activities: tuple


@dataclass(frozen=True)
class Record:
    scope: tuple
    through: int
    decisions: tuple
    source: str


class Study:
    calls = 0
    def evidence(self):
        return ('frame', ('codes',), ('constraints',))


class Field:
    scope = ('site','edition',2,'root')
    rules = {k:N(at=t,parties=('p','q')) for k,t in
             [('school',0),('workshop',0),('visit',2)]}
    def prefixes(self, record, *, admitted, budget):
        assert record in admitted
        if budget < 2:
            raise Held('incomplete history expansion')
        return tuple(N(scope=(*self.scope[:3],k),
                       prefix=N(record=record,occurred=frozenset((k,)),remaining=(('token',1),)))
                     for k in ('school','workshop'))


@pytest.fixture
def setup(monkeypatch):
    s, f = Study(), Field()
    rec = Record(f.scope,0,(),'fixture')
    request = Situated('p',f.scope,'q','fixture',('0',),('visit',))
    c = Exposure(f.scope,'instruction','p',(('school',),('workshop',)),'fixture')
    recmod, fam, batch = ModuleType('mastra.recipient'), ModuleType('mastra.families'), ModuleType('event_batch')
    def refine(s,finding,w,r,**kw):
        state = 'FEASIBLE' if w.scope[-1]=='workshop' and not kw['withdrawn'] else 'BLOCKED_IN_MODEL'
        return dict(source='retained',base='base',prefix=kw['prefix'],empirical_state=finding,
                    source_full_case_law=((('1',),1),),request=r,material=N(scope=w.scope,state=state),
                    usable_in_model=state=='FEASIBLE' and finding=='OBSERVED',selection=None,route_probability=None)
    recmod.refine, recmod.Situated, fam.Held = refine,Situated,Held
    batch.answer_many = lambda s,q: tuple(('retained-or-compatible',v) for v in q)
    monkeypatch.setitem(sys.modules,'mastra',ModuleType('mastra'))
    monkeypatch.setitem(sys.modules,'mastra.recipient',recmod)
    monkeypatch.setitem(sys.modules,'mastra.families',fam)
    monkeypatch.setitem(sys.modules,'event_batch',batch)
    def read(*, claims=(c,), request=request, admitted=(rec,c), finding='OBSERVED', **kwargs):
        return read_history(s,finding,f,rec,claims,request,admitted=admitted,slice_ref='base',**kwargs)
    return s,f,rec,c,request,recmod,read


def test_same_exposure_stocks_different_material_routes(setup):
    *_,read = setup
    answer = read(event_queries=('event',))
    a,b = answer.alternatives
    assert a.exposure == b.exposure == ('instruction',)
    assert a.prefix.remaining == b.prefix.remaining
    assert a.received['material'].state == 'BLOCKED_IN_MODEL'
    assert b.received['material'].state == 'FEASIBLE'
    assert answer.events == (('retained-or-compatible','event'),)
    assert answer.authority == 'HYPOTHETICAL_CONDITIONAL_SUPPORT_ONLY'


def test_independent_empirical_and_material_contrasts(setup):
    *_,read = setup
    initial = read()
    material = read(withdrawn=('host',))
    empirical = read(finding='OBSERVED_ZERO')
    assert initial.empirical == material.empirical != empirical.empirical
    states = lambda x: tuple(a.received['material'].state for a in x.alternatives)
    assert states(initial) == states(empirical) != states(material)
    assert not any(a.received['usable_in_model'] for a in empirical.alternatives+material.alternatives)


def test_custody_and_budget_refuse(setup):
    s,f,rec,c,request,_,read = setup
    with pytest.raises(Held,match='unbound historical'):
        read(request=replace(request,history_scope=()))
    other = replace(c,role='q')
    with pytest.raises(Held,match='another recipient'):
        read(claims=(other,),admitted=(rec,other))
    with pytest.raises(Held,match='incomplete'):
        read(budget=1)
    with pytest.raises(ValueError,match='unbound exposure'):
        read(admitted=(rec,))


def test_changed_receipt_and_family_refuse(setup,monkeypatch):
    s,f,rec,c,request,mod,read = setup
    original=mod.refine
    def changed(*args,**kw):
        x=original(*args,**kw)
        if args[2].scope[-1]=='workshop': x['source']='changed'
        return x
    monkeypatch.setattr(mod,'refine',changed)
    with pytest.raises(Held,match='source or material scope'):
        read()
    monkeypatch.setattr(mod,'refine',original)
    reads=iter((('old',),('new',)))
    monkeypatch.setattr(s,'evidence',lambda:next(reads))
    with pytest.raises(Held,match='evidence changed'):
        read()


def test_batch_mode_calls_real_proposed_refine_many(setup,monkeypatch):
    from pathlib import Path
    s,f,rec,c,request,mod,read=setup
    baseline=read()
    prefix=f.prefixes
    def worlds(*a,**kw):
        out=prefix(*a,**kw)
        for w in out:
            w.options=lambda activities,withdrawn,w=w: N(scope=w.scope,state='FEASIBLE' if w.scope[-1]=='workshop' and not withdrawn else 'BLOCKED_IN_MODEL')
        return out
    monkeypatch.setattr(f,'prefixes',worlds)
    ns=dict(Situated=Situated,Held=Held,refine=mod.refine,_resolve=lambda s,finding:None)
    exec(Path(__file__).with_name('refine_many.py').read_text(),ns)
    monkeypatch.setattr(mod,'refine_many',ns['refine_many'],raising=False)
    assert read(batch=True)==baseline
    with pytest.raises(ValueError,match='explicit batch'):
        read(batch='yes')
    monkeypatch.setattr(mod,'refine_many',lambda *a,**kw:())
    with pytest.raises(Held,match='lost historical'):
        read(batch=True)
