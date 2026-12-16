from pathlib import Path
import os
from dataclasses import dataclass
from collections import Counter
from fractions import Fraction as F
from types import SimpleNamespace as NS
from unittest.mock import patch
import sys
import pytest
from B107_A93_FOCUSED_CHALLENGE import source_fragments,fixture,DiscoveryHold,Held,capture
from B108_LOCAL_SCIENTIFIC_CUSTODY import guarded_receive,local_transaction,CustodyChanged,LocalState


# These direct tests use exact A93 source slices if present. The release harness
# can also run against an authenticated source checkout via B107's verifier.
def src():
    if os.environ.get('PYAT_A93_CANDIDATE'):return source_fragments(Path(os.environ['PYAT_A93_CANDIDATE']),False)
    p=Path(__file__).with_name('a93-fragments')
    if not p.exists():pytest.skip('exact A93 source slices required; extract via B107')
    return source_fragments(p,True)


def owner():
    o,p,a,c,m,poison=fixture(src(),patched=True)
    m['mastra.rivals']._receive=lambda s,r,i:guarded_receive(s,r,i,held=DiscoveryHold)
    return o,p,a,c,m,poison


def call(o,p,a,c,m,issuer,jobs=1):
    with patch.dict(sys.modules,m):return c['receive_offer'](o,p.request,p,a,admitted=(p.request,p,a),issuer=issuer,jobs=jobs)


def test_exact_a93_score_and_cache_mutation_refused_before_adoption():
    o,p,a,c,m,poison=owner(); panel=o.panels[('X','Y')]; scores=panel.scores; prior=capture(o); proposals=tuple(x.axes for x in o.propose())
    def mutate(_):scores.clear();o.numerical[('new-answer',1,32)]=poison;return object()
    with pytest.raises(DiscoveryHold,match='before adoption'):call(o,p,a,c,m,mutate)
    assert o.calls==1 and capture(o)==prior and not o.acquired and a.request not in o.panels
    assert panel.scores is scores and tuple(scores)==('Y',) and not o.numerical
    assert tuple(x.axes for x in o.propose())==proposals


def test_exact_a93_ref_and_exception_mutation_restored():
    for raises in (False,True):
        o,p,a,c,m,_=owner(); refs=o.refs; prior=capture(o)
        def mutate(_):
            refs['Y']='changed'
            if raises:raise RuntimeError('issuer failed')
            return object()
        with pytest.raises(RuntimeError if raises else DiscoveryHold):call(o,p,a,c,m,mutate)
        assert o.refs is refs and refs['Y']=='Y' and capture(o)==prior and not o.acquired and o.calls==int(not raises)


def test_exact_a93_valid_and_retained_controls():
    for retained,jobs in ((False,0),(False,1),(True,0)):
        o,p,a,c,m,_=owner(); issued=[]
        if retained:o.acquired.append(object())
        def issue(axes):issued.append(axes);return object()
        q=call(o,p,a,c,m,issue,jobs)
        assert q.fresh==jobs and len(issued)==jobs and o.calls==jobs
        assert (a.request in o.panels)==bool(retained or jobs)


def test_failed_learn_and_postcheck_restore_local_state_not_spent_call():
    o,p,a,c,m,_=owner(); prior=capture(o); old_learn=o.learn
    def fail(axes):old_learn(axes);raise RuntimeError('after local learn')
    o.learn=fail
    with pytest.raises(RuntimeError):call(o,p,a,c,m,lambda _:object())
    assert capture(o)==prior and not o.numerical and not o.acquired and o.calls==1
    o,p,a,c,m,_=owner(); prior=capture(o)
    with pytest.raises(DiscoveryHold):
        with local_transaction(o):
            assert call(o,p,a,c,m,lambda _:object()).fresh==1
            raise DiscoveryHold('adapter after-state refused')
    assert capture(o)==prior and not o.acquired and not o.numerical and o.calls==1


def test_nested_actual_shape_graph_alias_and_record_change():
    @dataclass(frozen=True)
    class Pattern:
        counts:dict
    @dataclass(frozen=True)
    class Forecast:
        best:Pattern
        remaining_by_order:dict
    o,*_=owner(); score=Forecast(Pattern({():Counter({0:2,1:1})}),{1:4}); o.numerical['k']=score
    old=score.best.counts[()]; o.panels[('X','Y')].scores['Y']=score
    state=LocalState(o); old[0]=100;score.remaining_by_order.clear(); assert not state.unchanged(); state.restore()
    assert score.best.counts[()] is old and old[0]==2 and score.remaining_by_order=={1:4} and state.unchanged()
    with pytest.raises(CustodyChanged,match='cap'):LocalState(o,node_cap=1)
