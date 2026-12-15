"""Exact proposed owner function under explicit test doubles; not owner runtime."""
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace as N
import pytest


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


class Field:
    def __init__(self, i):
        self.scope = ('site',str(i))
        self.i = i
        self.calls = 0
    def options(self, activities, *, withdrawn):
        self.calls += 1
        return N(scope=self.scope,state='FEASIBLE' if self.i%2 and not withdrawn else 'BLOCKED_IN_MODEL')


@pytest.fixture
def court():
    calls = dict(refine=0,resolve=0)
    def refine(s,finding,f,r,**kw):
        calls['refine']+=1
        material=f.options(r.activities,withdrawn=kw['withdrawn'])
        return dict(source='receipt',base='base',prefix=kw['prefix'],request=r,
                    empirical_state=finding,source_full_case_law=(('profile',1),),
                    material=material,usable_in_model=finding=='OBSERVED' and material.state=='FEASIBLE',
                    selection=None,route_probability=None)
    def resolve(s,finding):
        calls['resolve']+=1
        if s.revoked: raise Held('revoked source')
    ns=dict(Situated=Situated,Held=Held,refine=refine,_resolve=resolve)
    exec(Path(__file__).with_name('refine_many.py').read_text(),ns)
    return ns['refine_many'],refine,calls


def fixture(n):
    fields=[Field(i) for i in range(n)]
    req=Situated('p',fields[0].scope,'query','crosswalk',('0',),('visit',))
    return [(f,replace(req,history_scope=f.scope)) for f in fields]


@pytest.mark.parametrize('finding,withdrawn',[('OBSERVED',()),('OBSERVED_ZERO',()),('OBSERVED',('host',))])
def test_exact_parity_and_read_economy(court,finding,withdrawn):
    many,single,calls=court
    s=N(revoked=False)
    pairs=fixture(128)
    expected=tuple(single(s,finding,f,r,slice_ref='base',prefix=(),proposed=None,withdrawn=withdrawn) for f,r in pairs)
    assert calls['refine']==128
    calls['refine']=0
    actual=many(s,finding,pairs,slice_ref='base',withdrawn=withdrawn)
    assert actual==expected and calls=={'refine':1,'resolve':1}
    assert sum(f.calls for f,r in pairs)==256


def test_refuse_request_change_before_read(court):
    many,_,calls=court
    a,b=fixture(2)
    for key,value in [('position',('1',)),('activities',('other',)),('crosswalk','changed'),('source_query','other'),('history_scope',())]:
        with pytest.raises(Held,match='different'):
            many(N(revoked=False),'OBSERVED',(a,(b[0],replace(b[1],**{key:value}))),slice_ref='base')
    assert calls['refine']==0


def test_final_authority_revalidation(court,monkeypatch):
    many,_,_=court
    s=N(revoked=False)
    pairs=fixture(2)
    old=pairs[1][0].options
    def revoke(*a,**kw):
        s.revoked=True
        return old(*a,**kw)
    monkeypatch.setattr(pairs[1][0],'options',revoke)
    with pytest.raises(Held,match='revoked'):
        many(s,'OBSERVED',pairs,slice_ref='base')
