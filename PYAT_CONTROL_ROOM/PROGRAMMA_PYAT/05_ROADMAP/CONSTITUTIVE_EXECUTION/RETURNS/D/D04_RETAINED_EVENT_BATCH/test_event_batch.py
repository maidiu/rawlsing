from fractions import Fraction as F
from itertools import product
from time import perf_counter

import pytest
from mastra import event_batch as batch
from mastra.families import Basis, Bound, Event, Held, Inconsistent, Range, match


class Snapshot:
    def __init__(self, tables, *, n=4):
        self.basis = Basis('target', 'time', 'RAW', 'codes', ('members', n))
        self.domains = {a: ('0', '1') for axes, _ in tables.values() for a in axes}
        self.constraints = tuple(Bound(self.basis, name, Event(axes, frozenset((cell,))), F(k,n), F(k,n))
                                 for name,(axes,rows) in tables.items() for cell,k in rows.items())
        self.reads = 0

    def evidence(self):
        self.reads += 1
        return self.basis, self.domains, self.constraints


def test_exact_counts_and_orientation(monkeypatch):
    s = Snapshot({'ab': (('a','b'), {('0','0'):1, ('0','1'):0, ('1','0'):2, ('1','1'):1})})
    monkeypatch.setattr(batch, 'identify', lambda *a,**k: pytest.fail('solver unnecessary'))
    q = (batch.Query(match(a='1'),match(b='1')), batch.Query(match(b='1'),match(a='1')),
         batch.Query(match(a='0'),match(b='1')),
         batch.Query(match(a='1'),Event(('b',),frozenset())),
         batch.Query(Event(('a','b'),frozenset((('0','0'),('1','1'))))))
    a,b,c,d,e,again = batch.answer_many(s,(*q,q[0]))
    assert [v.observation[1:] for v in (a,b,c,d,e)] == [(1,1),(1,3),(0,1),(0,0),(2,4)]
    assert [v.result.lower for v in (a,b,c,d,e)] == [F(1),F(1,3),F(0),None,F(1,2)]
    assert d.result.may_be_undefined and not c.result.may_be_undefined
    assert a is again and s.reads == 2
    assert all(v.result.cells == 0 and not v.result.witnesses for v in (a,b,c,d,e))
    with pytest.raises(Held, match='unbound event state'):
        batch.answer_many(s,[batch.Query(match(a='missing'))])


def test_nested_conflict_and_zero(monkeypatch):
    monkeypatch.setattr(batch,'identify',lambda *a,**k: pytest.fail('solver unnecessary'))
    ab=(('a','b'),{('0','0'):1,('0','1'):0,('1','0'):2,('1','1'):1})
    s=Snapshot({'ab':ab,'a':(('a',),{('0',):1,('1',):3})})
    assert batch.answer_many(s,[batch.Query(match(a='1'))])[0].observation == ('a',3,4)
    wrong=Snapshot({'ab':ab,'a':(('a',),{('0',):2,('1',):2})})
    with pytest.raises(Inconsistent,match='disagree'):
        batch.answer_many(wrong,[batch.Query(match(a='1'))])
    incomplete=Snapshot({'ab':(('a','b'),{('0','0'):1})})
    with pytest.raises(Held,match='incomplete'):
        batch.answer_many(incomplete,[batch.Query(match(a='1'))])


def test_nonnested_never_assumes_common_law(monkeypatch):
    s=Snapshot({'ab':(('a','b'),{('0','0'):2,('1','1'):2}),
                'bc':(('b','c'),{('0','0'):2,('1','1'):2})})
    q=batch.Query(match(a='1'),match(c='1'))
    direct=batch.Query(match(a='1'),match(b='1'))
    seen=[]
    def identify(domains,basis,constraints,event,given,**kwargs):
        seen.append((event,given))
        return Range(F(1),F(1),False,('test double',),12,('ab','bc'))
    monkeypatch.setattr(batch,'identify',identify)
    a,b,c=batch.answer_many(s,[direct,q,q])
    assert a.observation == ('ab',2,2) and b.observation is None and b is c
    assert b.route == 'COMPATIBLE_LAW_ONLY' and seen == [(q.event,q.given)]
    seen.clear()
    batch.answer_many(s,[direct,direct])
    assert seen == [(match(),match())]
    def fail(*args,**kwargs):
        raise Inconsistent('no common law')
    monkeypatch.setattr(batch,'identify',fail)
    with pytest.raises(Inconsistent):
        batch.answer_many(s,[direct])


def test_post_read_refuses_changed_evidence(monkeypatch):
    s=Snapshot({'a':(('a',),{('0',):1,('1',):3})})
    other=Snapshot({'a':(('a',),{('0',):2,('1',):2})})
    reads=iter((s.evidence(),other.evidence()))
    monkeypatch.setattr(s,'evidence',lambda:next(reads))
    with pytest.raises(Held,match='changed during batch'):
        batch.answer_many(s,[batch.Query(match(a='1'))])


def test_representative_batch_counts(monkeypatch):
    monkeypatch.setattr(batch,'identify',lambda *a,**k: pytest.fail('solver unnecessary'))
    axes=tuple('abcdefghijkl')
    rows={cell:1 for cell in product(('0','1'), repeat=len(axes))}
    s=Snapshot({'large':(axes,rows)},n=len(rows))
    qs=[batch.Query(match(**{a:'1'}),match(l='1')) for a in axes[:-1]]*8
    start=perf_counter(); cold=batch.answer_many(s,qs); first=perf_counter()-start
    start=perf_counter(); warm=batch.answer_many(s,qs); repeat=perf_counter()-start
    assert cold == warm and all(x.observation[1:] == (1024,2048) for x in cold)
    assert s.reads == 4
    print('sourcefree table-only; cells',len(rows),'queries',len(qs),'distinct',len(set(qs)),
          'first_s',round(first,6),'repeat_s',round(repeat,6),'evidence_reads',s.reads)


def test_real_retained_owner_and_family(tmp_path,monkeypatch):
    # Existing MASTRA generated acquisition; no native source or issuer grant.
    from mastra.test_rivals import generated
    from mastra.families import identify
    e,s=generated(tmp_path,monkeypatch,True)
    e['path'].unlink()
    q=(batch.Query(match(Y='"1"'),match(X='"1"',W='"1"')),
       batch.Query(match(X='"1"',W='"1"'),match(Y='"1"')),
       batch.Query(match(Y='"1"'),match(P='"1"')))
    baseline=s.evidence(); old=s.evidence; reads=[]
    def read():
        reads.append(1)
        return old()
    monkeypatch.setattr(s,'evidence',read)
    start=perf_counter(); out=batch.answer_many(s,(*q,q[0])); first=perf_counter()-start
    start=perf_counter(); again=batch.answer_many(s,(*q,q[0])); repeat=perf_counter()-start
    key=lambda a: (a.query,a.route,a.observation,a.result.lower,a.result.upper,a.result.may_be_undefined)
    assert tuple(map(key,out))==tuple(map(key,again)) and len(reads)==4 and s.calls==0
    assert out[0].observation is not None and out[1].observation is not None
    assert out[2].route=='COMPATIBLE_LAW_ONLY' and out[2].observation is None
    assert out[0].result.lower == F(3,4)
    from mastra.predict import cells
    raw=cells(s.panels[tuple('XWYZ')].receipt)
    focal=[(r,n) for r,n in raw if r[:2]==('"1"','"1"')]
    assert out[0].observation[1:] == (sum(n for r,n in focal if r[2]=='"1"'),sum(n for r,n in focal))
    for query,answer in zip(q,out):
        expected=identify(baseline[1],baseline[0],baseline[2],query.event,query.given)
        assert (answer.result.lower,answer.result.upper,answer.result.may_be_undefined)==(
            expected.lower,expected.upper,expected.may_be_undefined)
    print('actual retained sourcefree first/repeat_s',first,repeat,'reads',len(reads))
