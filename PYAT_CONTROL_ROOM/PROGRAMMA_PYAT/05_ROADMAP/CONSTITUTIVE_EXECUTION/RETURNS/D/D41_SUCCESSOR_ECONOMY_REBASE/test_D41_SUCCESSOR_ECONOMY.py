"""Parity of D economy rebases over C76 conjunction and C77 stable filings."""
from types import FunctionType
from dataclasses import replace
from time import perf_counter
from statistics import median
import json
import pytest
import C69_CONTROL_CONSTITUTION as g
import C74_INTERPENETRATION as j
import D41_BASELINE_C69 as bg
import D41_BASELINE_C74 as bj
import test_C76_SHARED_AUTHORITY as c76
import test_C77_STABLE_FILINGS as c77
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_C77_STABLE_FILINGS import stable

def old_function(fn,m):
    f=FunctionType(fn.__code__,m.__dict__,fn.__name__,fn.__defaults__,fn.__closure__);f.__kwdefaults__=fn.__kwdefaults__;return f

def field_sig(f):return (f.scope,dict(f.initial),dict(f.rules),f.obligations)
def family_sig(f):return (f.state,tuple((c.recipes,c.rules,field_sig(c.field)) for c in f.cases))
def join_sig(r):return (r.state,tuple((x.identity,x.origins,field_sig(x.field)) for x in r.cases))

def parity(new,old,sig):
    def checked(*a,**k):
        try:before=old(*a,**k)
        except (DiscoveryHold,ValueError) as e:
            with pytest.raises(type(e)) as exc:new(*a,**k)
            assert str(exc.value)==str(e);raise
        after=new(*a,**k);assert sig(before)==sig(after);return after
    return checked

def test_exact_stable_filing_and_authorization_receipts(monkeypatch):
    check=parity(g.compose,old_function(bg.compose,g),family_sig)
    monkeypatch.setattr(c77,'compose',check)
    c77.test_same_filing_universe_and_no_invented_channel()

def test_exact_conjunctive_authority_receipts(monkeypatch):
    check=parity(j.compose,old_function(bj.compose,j),join_sig)
    monkeypatch.setattr(c76,'compose',check)
    c76.test_distinct_authorities_on_one_productive_act()

def test_stable_filing_cost_reuse_and_refusal(monkeypatch):
    c,ad=stable(True);count=[0];orig=g.digest
    def digest(x):count[0]+=1;return orig(x)
    monkeypatch.setattr(g,'digest',digest)
    before=old_function(bg.compose,g)(c,admitted=ad);old=count[0];count[0]=0
    after=g.compose(c,admitted=ad);new=count[0]
    assert family_sig(before)==family_sig(after) and old>new
    assert len({id(x.field.solver) for x in after.cases})==len(after.cases)
    removed=c.filings[0].filings[-1]
    with pytest.raises(DiscoveryHold):g.compose(c,admitted=tuple(x for x in ad if x!=removed))
