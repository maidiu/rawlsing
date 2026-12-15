"""Actual MASTRA owner court; run after adopting D07 event_batch.py."""
import pytest
from mastra import event_batch as b
from mastra.families import match,identify,Inconsistent
@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_actual_retained_covered_family(tmp_path,monkeypatch,mode):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    e=acquire(tmp_path,mode);s=study(e)
    s.learn("XWYZ");s.learn("XWPQ");e["path"].unlink()
    basis,domains,bounds=s.evidence()
    direct=(b.Query(match(Y='"1"'),match(X='"1"',W='"1"')),
            b.Query(match(P='"1"'),match(X='"1"',W='"1"')))
    called=[]
    def counted(*a,**k):called.append(1);return identify(*a,**k)
    monkeypatch.setattr(b,"identify",counted)
    results=b.answer_many(s,direct)
    assert not called and s.calls==0
    for q,r in zip(direct,results):
        expected=identify(domains,basis,bounds,q.event,q.given)
        assert r.observation is not None
        assert (r.result.lower,r.result.upper,r.result.may_be_undefined)==(expected.lower,expected.upper,expected.may_be_undefined)
    q=b.Query(match(Y='"1"'),match(P='"1"'))
    result=b.answer_many(s,[q])[0]
    assert len(called)==1 and result.observation is None and result.route=="COMPATIBLE_LAW_ONLY"
