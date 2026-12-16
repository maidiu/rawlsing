from dataclasses import replace
from B117_HYBRID_ASSESSMENT_RECEIPTS import certify,verify
from B102_PROOF_WIRE import encode,decode
from test_B115_HYBRID_QUANTITATIVE_COURT import huge
from test_B106_PARTIAL_QUANTITATIVE_POLICY import args

def opts(k):return {x:k[x] for x in ('left_n','right_n')}

def test_analytic_only_and_evidence_identity(monkeypatch):
    a,k=huge();k=opts(k);q=certify(*a,**k);c=q['receipt']
    assert q['status']=='VERIFIED' and c.cover is None and c.direct is None
    import B117_HYBRID_ASSESSMENT_RECEIPTS as m
    monkeypatch.setattr(m,'assess',lambda *a,**k: (_ for _ in ()).throw(AssertionError('search')))
    assert verify(decode(encode(c)),*a,**k)==q['labels']
    assert verify(replace(c,labels=c.labels[:-1]),*a,**k) is None
    assert verify(c,a[0],('other','v1'),*a[2:],**k) is None

def test_mixed_contingency_and_universal_replay(monkeypatch):
    a,k=args(False);k=opts(k);q=certify(*a,**k);c=q['receipt']
    assert q['status']=='VERIFIED' and c.cover is not None
    assert set(s for _,s in q['labels'])=={'CONTINGENT','IMPOSSIBLE'}
    import B117_HYBRID_ASSESSMENT_RECEIPTS as m
    import B98_QUANTITATIVE_RIVALS as b
    def fail(*a,**kw):raise AssertionError('search')
    monkeypatch.setattr(m,'assess',fail);monkeypatch.setattr(b,'query',fail)
    assert verify(decode(encode(c)),*a,**k)==q['labels']
    assert verify(replace(c,cover=None),*a,**k) is None

def test_direct_witness_and_held_are_not_exclusion():
    a,k=args(False);k=dict(opts(k),allocation_options={'allocation_cap':1});q=certify(*a,**k);c=q['receipt']
    assert c.direct is not None and c.cover is None
    assert verify(decode(encode(c)),*a,**k)==q['labels']
    assert verify(replace(c,direct=None,direct_budget=0),*a,**k) is None
    assert verify(replace(c,direct_budget=4097),*a,**k) is None
