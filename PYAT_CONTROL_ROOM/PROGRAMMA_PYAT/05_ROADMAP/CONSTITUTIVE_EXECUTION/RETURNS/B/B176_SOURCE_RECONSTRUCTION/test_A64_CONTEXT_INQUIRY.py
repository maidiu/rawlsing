"""A64 actual generated retained Study; no original issuance or science grant."""
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study


def test_common_owner_discovery_prediction_and_context_continuation(tmp_path):
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    p=s.learn('XWYZ'); s.learn('XWPQ')
    atlas=s.discover_relations(p.axes,budget=100,max_order=2)
    relation=next(r for r in atlas['atlas'].relations
                  if r.pair==('Y','Z') and r.context==('X','W'))
    assert relation.interaction==(4,4) and atlas['receipt']==p.receipt.ref
    assessment=s.assess_context_prediction(p.axes,'Z',('Y',),('X','W'),
                                            budget=1,max_order=1)
    assert assessment['assessment'].cases==16 and s.calls==0
    fresh,_,_=issue_followup(e,targets=('Y','Q'))
    s.acquired.append(fresh); s.learn(('Y','Q'))
    focus=('Y','Q','X','W')
    nominations,_=s.nominate_contexts(budget=1000,max_order=2)
    q=next(q for q in nominations if q['focus']==focus)
    assert all((v[0].value,v[1].value)==(-4,4) for v in q['limits'])
    proof=s.adjudicate_context(q,offer_budget=1)
    assert all(p.selected==focus for p in proof['proof'])
    denied=s.pursue_context(budget=1000,max_order=2,rounds=2,focus=focus,
                             offer_budget=1)
    assert denied[-1]['state']=='NO_AUTHORIZED_DISCRIMINANT' and s.calls==0
    pending=s.pursue_context(budget=1000,max_order=2,rounds=2,focus=focus,
                              authorized_offers=(focus,),offer_budget=1)
    assert pending[-1]['state']=='NO_ISSUER_OR_BUDGET' and s.calls==0
    seen=[]
    def issuer(axes):
        seen.append(axes)
        return issue_followup(e,targets=axes)[0]
    done=s.pursue_context(budget=1000,max_order=2,rounds=2,focus=focus,
                           authorized_offers=(focus,),offer_budget=1,jobs=1,issuer=issuer)
    assert seen==[focus] and s.calls==1
    assert [r['state'] for r in done]==['RECEIVED','OBSERVED_FOCUS']
    assert done[-1]['observed'][1]==s.panels[focus].receipt.ref
    assert s.panels[p.axes].receipt.ref==p.receipt.ref
    e['path'].unlink()
    assert s.discover_relations(focus,budget=100,max_order=2)['atlas'].cases==16
    with pytest.raises(ValueError,match='finite inquiry'):
        s.pursue_context(budget=1,max_order=1,rounds=1,jobs=1)
