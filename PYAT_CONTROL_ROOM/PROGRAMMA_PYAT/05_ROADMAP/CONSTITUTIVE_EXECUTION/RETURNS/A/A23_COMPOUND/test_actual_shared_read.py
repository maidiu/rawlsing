"""Actual-owner parity and work comparison; requires applying A24 owner patch."""
import pytest
from time import perf_counter
import test_actual_history_recipient as original


def semantic(reading):
    def route(r):
        return (r.activities,tuple(sorted(r.burdens.items())),r.vetoes,r.unresolved,r.dependencies)
    def answer(a):
        m=a.received["material"]
        return (a.scope,a.prefix,a.exposure,a.received["source"],a.received["base"],
                a.received["prefix"],a.received["empirical_state"],
                a.received["source_full_case_law"],a.received["usable_in_model"],
                m.state,m.exhaustive,frozenset(map(route,m.routes)),
                None if m.cuts is None else frozenset(m.cuts))
    return (reading.root_scope,reading.record,reading.claims,reading.empirical,
            tuple(map(answer,reading.alternatives)),reading.events,reading.authority)


@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_actual_shared_read_parity(tmp_path,monkeypatch,mode):
    from mastra import recipient
    read=original.read_history
    single=recipient.refine
    calls=[]
    def counted(*args,**kwargs):
        calls.append(1)
        return single(*args,**kwargs)
    monkeypatch.setattr(recipient,"refine",counted)
    def compare(*args,**kwargs):
        calls.clear()
        start=perf_counter()
        baseline=read(*args,**kwargs)
        first=perf_counter()-start
        original_calls=len(calls)
        calls.clear()
        start=perf_counter()
        candidate=read(*args,batch=True,**kwargs)
        second=perf_counter()-start
        assert semantic(candidate)==semantic(baseline)
        assert original_calls==len(baseline.alternatives) and len(calls)==1
        print("actual histories",original_calls,"refine",original_calls,"->",len(calls),
              "wall_s",first,second)
        return candidate
    monkeypatch.setattr(original,"read_history",compare)
    original.test_history_recipient_actual(tmp_path,mode)
