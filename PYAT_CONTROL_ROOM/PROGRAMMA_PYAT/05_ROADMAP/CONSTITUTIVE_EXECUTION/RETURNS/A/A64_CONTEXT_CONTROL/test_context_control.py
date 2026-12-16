"""Scoped execution of exact extracted common Study method and _receive.
Controlled retained reader, solver and issuance ports, not a native court.
"""
from pathlib import Path
from types import ModuleType, SimpleNamespace
import sys
import pytest

class Held(RuntimeError): pass

HERE=Path(__file__).parent
fragment=HERE/('pursue_context.after' if '--fixed' in sys.argv else 'pursue_context.before')
# Use environment selection for pytest, which does not accept --fixed.
import os
fragment=HERE/('pursue_context.after' if os.getenv('A64_FIXED') else 'pursue_context.before')

@pytest.fixture
def owner(monkeypatch):
    m=ModuleType('mastra'); m.__path__=[]
    r=ModuleType('mastra.rivals'); r.Held=Held
    exec((HERE/'receive.fragment').read_text(),r.__dict__)
    monkeypatch.setitem(sys.modules,'mastra',m)
    monkeypatch.setitem(sys.modules,'mastra.rivals',r)
    ns={'Held':Held}
    exec('class Owner:\n'+fragment.read_text(),ns)
    return ns['Owner']

Q=('A','B','C')

def make(owner, mutate_at=None, retained=False):
    s=owner(); s.meanings={'A':'A','B':'B','C':'C'}; s.calls=0; s.acquired=[]
    def panel(q): return SimpleNamespace(axes=q,receipt=SimpleNamespace(ref='obs:'+''.join(q)),product_root='r:'+''.join(q),components=tuple((a,a) for a in q))
    s.panels={('A','B'):panel(('A','B'))}; s._roles=lambda q:None
    seen=[]; n=0
    def evidence():
        nonlocal n
        n+=1
        if n==mutate_at: s.meanings['A']='CHANGED'
        return tuple(s.panels)
    s.evidence=evidence
    s.nominate_contexts=lambda **kw: ((dict(focus=Q,state='THREE_MARGIN_UNRESOLVED'),),()) if Q not in s.panels else ((),())
    s.adjudicate_context=lambda q,**kw:dict(proof=(SimpleNamespace(selected=Q),))
    s.project=lambda q:dict(answer=object() if retained else None,route='NO_SINGLE_RETAINED_JOINT')
    def learn(q): s.panels[q]=panel(q)
    s.learn=learn
    def issuer(q): seen.append(q); return object()
    return s,seen,issuer

def run(s,**kw):
    return s.pursue_context(budget=10,max_order=1,rounds=kw.pop('rounds',2),focus=Q,**kw)

def test_no_authorization_or_issuer(owner):
    s,seen,issuer=make(owner)
    assert run(s,issuer=issuer,jobs=1)[-1]['state']=='NO_AUTHORIZED_DISCRIMINANT'
    assert run(s,authorized_offers=(Q,))[-1]['state']=='NO_ISSUER_OR_BUDGET'
    assert not seen and s.calls==0 and Q not in s.panels

def test_round_limit_never_issues(owner):
    s,seen,issuer=make(owner)
    assert run(s,rounds=1,authorized_offers=(Q,),issuer=issuer,jobs=1)[-1]['state']=='ROUND_LIMIT'
    assert not seen and s.calls==0

def test_actual_receive_reuses_or_issues(owner):
    for retained in (False,True):
        s,seen,issuer=make(owner,retained=retained)
        t=run(s,authorized_offers=(Q,),issuer=issuer,jobs=1)
        assert [r['state'] for r in t]==['RECEIVED','OBSERVED_FOCUS']
        assert s.calls==int(not retained) and len(seen)==int(not retained)
        assert t[0]['new_issuances']==int(not retained)
        assert t[1]['observed'][0]==Q

def test_last_read_changed_meaning_must_refuse_before_issuer(owner):
    s,seen,issuer=make(owner,mutate_at=2)
    with pytest.raises(Held,match='changed grounds'):
        run(s,authorized_offers=(Q,),issuer=issuer,jobs=1)
    assert not seen and s.calls==0

def test_terminal_observed_read_cannot_report_stale_meaning(owner):
    s,seen,issuer=make(owner,mutate_at=2)
    s.learn(Q)
    with pytest.raises(Held,match='changed grounds'):
        run(s,authorized_offers=(Q,),issuer=issuer,jobs=1)
    assert not seen

def test_post_receive_revalidation_refuses_changed_meaning(owner):
    s,seen,issuer=make(owner,mutate_at=3)
    with pytest.raises(Held,match='changed prior pinned grounds'):
        run(s,authorized_offers=(Q,),issuer=issuer,jobs=1)
    assert seen==[Q] and s.calls==1
