"""Scoped execution of exact extracted common Study method and _receive.
Controlled retained reader, solver and issuance ports, not a native court.
"""
from pathlib import Path
from types import ModuleType, SimpleNamespace
import sys
import pytest

class Held(RuntimeError): pass

HERE=Path(__file__).parent
fragment=HERE/'pursue_context.fragment'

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

def test_replay_attaches_only_after_nominated_request(owner):
    s,seen,issuer=make(owner)
    product=object(); visibility=[]
    def project(q):
        visibility.append(tuple(s.acquired))
        return dict(answer=object() if product in s.acquired else None,route='NO_SINGLE_RETAINED_JOINT')
    s.project=project
    t=run(s,authorized_offers=(Q,),jobs=1,_replay_products=(product,))
    assert visibility==[(),(product,)]
    assert [x['state'] for x in t]==['RECEIVED','OBSERVED_FOCUS']
    assert t[0]['new_issuances']==1 and s.calls==0 and not seen
    assert s.acquired==[product]


def test_replay_unused_product_and_changed_request_refused(owner):
    s,seen,issuer=make(owner)
    with pytest.raises(Held,match='unconsumed historical'):
        run(s,jobs=1,_replay_products=(object(),))
    assert not s.acquired and not seen and s.calls==0
    with pytest.raises(Held,match='did not answer exact request'):
        run(s,authorized_offers=(Q,),jobs=1,_replay_products=(object(),))
    assert not s.acquired and not seen and s.calls==0


def test_replay_cannot_use_live_issuer_or_expose_future_product(owner):
    s,seen,issuer=make(owner)
    with pytest.raises(Held,match='only independently reopened'):
        run(s,authorized_offers=(Q,),jobs=1,issuer=issuer,_replay_products=(object(),))
    with pytest.raises(Held,match='unconsumed historical'):
        run(s,authorized_offers=(Q,),jobs=1,rounds=1,_replay_products=(object(),))
    assert not s.acquired and not seen and s.calls==0


def test_replay_retained_answer_does_not_consume_a_future_product(owner):
    s,seen,issuer=make(owner,retained=True)
    with pytest.raises(Held,match='unconsumed historical'):
        run(s,authorized_offers=(Q,),jobs=1,_replay_products=(object(),))
    assert not s.acquired and not seen and s.calls==0


def recorder():
    # Controlled canonical ports. Exact production canonicalizer and native
    # retained replay are covered only by the unexecuted common owner court.
    import json,hashlib
    from dataclasses import asdict
    def canonical_json(x):
        return json.dumps(x,sort_keys=True,separators=(',',':'))
    ns={'Held':Held,'asdict':asdict,'_root':lambda p:p.root,
        'canonical_json':canonical_json,'_material':lambda v:json.loads(canonical_json(v)),
        'semantic_hash':lambda v:hashlib.sha256(canonical_json(v).encode()).hexdigest()}
    exec((HERE/'context_record.fragment').read_text(),ns)
    return ns


def full_ports(owner, witness='a'):
    from dataclasses import dataclass
    @dataclass(frozen=True)
    class Premise:
        observed:int
    s,seen,issuer=make(owner)
    def nominate(**kw):
        return ((dict(focus=Q,state='THREE_MARGIN_UNRESOLVED',problem=Premise(8),
                limits=((SimpleNamespace(value=-2),SimpleNamespace(value=2)),None),
                grounds=('r:A','r:B'),meanings=(Premise(1),),basis=Premise(8),proposal=Q),),()) if Q not in s.panels else ((),())
    s.nominate_contexts=nominate
    s.adjudicate_context=lambda q,**kw:dict(focus=Q,proof=(SimpleNamespace(selected=Q,
            conflict=(witness,),rejected=((('A',),witness),),cells=16),),
            offers=(('A',),Q),unsearched=0,undefined=(False,True),grade='TEST_ONLY')
    return s,seen


def test_recorded_acquisition_and_exact_reopened_replay(owner):
    ns=recorder();live,seen=full_ports(owner);product=SimpleNamespace(root='r:new')
    def issue(q): seen.append(q);return product
    args=dict(budget=10,max_order=1,rounds=2,focus=Q,authorized_offers=(Q,),jobs=1)
    trail,step=ns['context_step'](live,issuer=issue,**args)
    assert step['products']==['r:new'] and live.calls==1 and seen==[Q]
    assert ns['_context_history'](live)==(ns['canonical_json'](step),)
    cold,seen2=full_ports(owner,witness='different arbitrary solver witness')
    cold.project=lambda q:dict(answer=object() if product in cold.acquired else None,route='NO_SINGLE_RETAINED_JOINT')
    _,replayed=ns['_context_step'](cold,step['options'],replay_products=(product,))
    assert replayed==step and cold.calls==0 and not seen2
    assert ns['_context_history'](cold)==ns['_context_history'](live)
    assert ns['_context_cost'](step,round_budget=2,scan_budget=20,offer_budget=32,cell_budget=65536,timeout_ms=10000)==(2,20)
    with pytest.raises(Held,match='context replay budget'):
        ns['_context_cost'](step,round_budget=1,scan_budget=20,offer_budget=32,cell_budget=65536,timeout_ms=10000)


def test_recorder_refuses_invalid_live_job_budget_before_issuer(owner):
    ns=recorder();s,seen=full_ports(owner)
    with pytest.raises(ValueError,match='finite recorded'):
        ns['context_step'](s,budget=10,max_order=1,rounds=1,focus=Q,jobs=2,
            issuer=lambda q:seen.append(q))
    assert not seen and s.calls==0 and not ns['_context_history'](s)
