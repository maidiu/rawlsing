"""Actual-owner test; run on pinned MASTRA with B23 proposal applied. NOT_RUN here."""
from types import SimpleNamespace
from dataclasses import replace
import B08_ECONOMY_FIXTURE as fixture
from mastra.test_cycle import study
from mastra.field import Activity, Field, Record
from mastra.participation import PracticeAnalogy, discover_profiles, investigate_transfer


def test_refine_beyond_failed_minimal_profiles(tmp_path, monkeypatch):
    pd, original = fixture.pd, fixture._fixture
    def district(name):
        def frame(rows, columns):
            for i,row in enumerate(rows):
                pair = ('00','01','10','00')[i%4] if name=='origin' else ('01','10')[i] if i<2 else '11'
                row[:4] = [str(i%2), pair[0], str(int(pair=='00')), pair[1]]
            return pd.DataFrame(rows, columns=columns)
        path = tmp_path/name
        path.mkdir()
        with monkeypatch.context() as m:
            m.setattr(fixture,'pd',SimpleNamespace(DataFrame=frame))
            m.setattr(fixture,'_fixture',lambda tag:original(tag+name))
            e=fixture.acquire(path)
        s=study(e)
        s.learn('XWYZ' if name=='origin' else 'XWZ')
        e['path'].unlink()
        return s
    origin, receiving = district('origin'),district('receiving')
    axes=tuple('XWYZ')
    f=Field('school','term',2,{},[Activity(str(i),2,(str(i),'school'),'lesson') for i in range(4)])
    record=Record(f.scope,2,tuple((k,True) for k in f.rules),'generated attendance')
    a=PracticeAnalogy(axes,origin.panels[axes].receipt.ref,tuple(origin.meanings[k] for k in axes),
        'Y',tuple((k,k,receiving.refs[k],receiving.meanings[k]) for k in 'WZ'),
        receiving.evidence()[0],f.scope,tuple((k,k) for k in f.rules),'hypothetical comparable teaching')
    kw=dict(admitted=(record,),min_excluded=1)
    base=discover_profiles(origin,receiving,f,a,record,**kw)
    assert {r.predictors:r.conclusion for r in base.rivals}=={
        ('W',):'CONTRADICTED',('Z',):'CONTRADICTED'}
    extended=discover_profiles(origin,receiving,f,a,record,**kw,refinement_budget=1)
    assert extended.refinement_status=='EXHAUSTED'
    joint=next(r for r in extended.rivals if r.predictors==('W','Z'))
    assert joint.conclusion=='REQUIRES_UNSEEN_PROFILE'
    assert joint.unseen.cells=={('"1"','"1"')}
    assert set(r.predictors for r in extended.rivals)=={('W',),('Z',),('W','Z')}
    trail=investigate_transfer(origin,receiving,f,a,record,**kw,offers=(),refinement_budget=1)
    j=next(i for i,r in enumerate(trail[-1].discovery.rivals) if r.predictors==('W','Z'))
    assert tuple(t.conclusion for t in trail[-1].tests[j])==('IMPOSSIBLE','ALL_COHORTS')
    assert origin.calls==receiving.calls==0
