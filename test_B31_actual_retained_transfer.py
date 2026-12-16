"""Full actual retained generated source court; authored NOT_RUN in B host.
Apply B31 combined owner patch, B23 A22 reader patch and B24 history patch.
"""
from dataclasses import replace
from itertools import product
from types import SimpleNamespace
from mastra.field import Activity,Field,Record
from mastra.participation import PracticeAnalogy
from mastra.test_cycle import study
from historical_transfer import investigate_history
import B08_ECONOMY_FIXTURE as fixture


def test_actual_cold_retained_refinement_and_history(tmp_path,monkeypatch):
    pd,original=fixture.pd,fixture._fixture
    mixed=tuple(c for c in product('01',repeat=3) if c!=('1','1','1'))
    def district(name):
        def frame(rows,columns):
            for i,row in enumerate(rows):
                if name=='origin':
                    x,w,z=mixed[i%len(mixed)]
                    y=str(int((x,w,z)==('0','0','0')))
                else:
                    x=str(i%2); w=str(1-i%2); z=str((i//2)%2); y='0'
                row[:4]=[x,w,y,z]
            return pd.DataFrame(rows,columns=columns)
        d=tmp_path/name;d.mkdir()
        with monkeypatch.context() as m:
            m.setattr(fixture,'pd',SimpleNamespace(DataFrame=frame))
            m.setattr(fixture,'_fixture',lambda tag:original(tag+name))
            e=fixture.acquire(d)
        s=study(e)
        if name=='origin':
            s.learn('XWYZ')
        else:
            for k in 'XWZ':s.learn((k,))
        e['path'].unlink()
        return s
    source,receiving=district('origin'),district('receiving')
    axes=tuple('XWYZ')
    f=Field('district','term',1,{},tuple(Activity(str(i),0,(str(i),),'generated practice') for i in range(10)))
    r=Record(f.scope,0,tuple((str(i),True) for i in range(9)),'independent generated attendance')
    a=PracticeAnalogy(axes,source.panels[axes].receipt.ref,tuple(source.meanings[k] for k in axes),'Y',
          tuple((k,k,receiving.refs[k],receiving.meanings[k]) for k in 'XWZ'),receiving.evidence()[0],
          f.scope,tuple((k,k) for k in f.rules),'explicit fixture analogy')
    assert tuple('XW') not in receiving.panels
    assert receiving.project(tuple('XW'))['answer'] is not None
    out=investigate_history(source,receiving,f,a,r,admitted=(r,),min_excluded=1,
                            offers=(tuple('XW'),),refinement_budget=4)
    before,after=out.root.rounds
    assert before.request==tuple('XW') and after.request is None
    j=next(i for i,x in enumerate(before.discovery.rivals) if x.predictors==tuple('XWZ'))
    assert before.tests[j][0].conclusion=='IMPOSSIBLE' and before.tests[j][1].conclusion=='DEPENDS_ON_COHORT'
    assert not before.tests[j][1].packages
    assert all(b.conclusion=='IMPOSSIBLE' for _,b in after.tests)
    assert len(out.histories)==2 and out.executed_reach==0 and out.next_operation.startswith('REOPEN_ANALOGY')
    assert receiving.calls==source.calls==0
