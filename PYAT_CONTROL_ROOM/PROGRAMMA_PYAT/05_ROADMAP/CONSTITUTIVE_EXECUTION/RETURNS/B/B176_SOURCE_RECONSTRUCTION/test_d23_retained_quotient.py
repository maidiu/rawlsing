"""Actual retained learned origins: exact quotient vs full projected histories."""
from dataclasses import replace
from time import perf_counter
import pytest
import test_C48_NATIVE_REVISION as fixture
from test_d21_retained_future import cold_source
from mastra.families import Held,match
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import Continuation,ContinuationChoice,ChoiceInformation,project_learned_courses
from C55_MATERIAL_OVERLAY import FutureChange,FutureOverlay
from rawlsing_next.pre553_empirical_objects import canonical_json


def test_retained_exact_quotient(tmp_path,monkeypatch):
    monkeypatch.setattr(fixture,'source',cold_source)
    sources,families,fields,prep,menu,ad,probe,positive,negative,es,resolvers=fixture.native_context(tmp_path,with_courses=True,earlier_target_count=33)
    q=menu.premise;later=q.arms[1];f=families[1];states=tuple(canonical_json(str(v)) for v in (0,1))
    def course(activity,value):
        model=replace(later.model,axes=(('B',f.refs['B'],f.meanings['B']),),links=(Participation(activity,'p',match(B=states[value]),'independent modeled future profile'),))
        return Continuation(q,model,(activity,),(),'test-only profile continuity','independent future activity')
    train=course('train',0);care=course('care',1)
    info=ChoiceInformation(q,(probe,),later.record.through,'test office','hypothetical predecision disclosure')
    choice=ContinuationChoice(q,(('train',train),('care',care)),'independent open institution',coverage_budget=256,information=info)
    ad=(*ad,train,care,train.model,care.model,info)
    def run(c):
        start=perf_counter();result=project_learned_courses(sources,families,fields,prep,menu,(c,),admitted=(*ad,c));elapsed=perf_counter()-start
        cov=result.courses[0].research.coverage
        print('QUOTIENT',c.coverage_quotient,cov.states_checked,round(elapsed,3),[(x.signature[1],x.state) for x in cov.signatures],flush=True)
        return result,cov
    full,a=run(choice);compact,b=run(replace(choice,coverage_quotient=True))
    assert {x.signature:x.state for x in a.signatures}=={x.signature:x.state for x in b.signatures}
    assert a.information==b.information and b.enumeration=='EXACT_CONTINUATION_EQUIVALENCE_CLASSES'
    assert all(x.state=='EVERY_PAST_SUPPORTS_CONTINUATION' for x in b.signatures)
    assert b.states_checked<a.states_checked
    with pytest.raises(Held,match="incomplete historical continuation coverage"):
        run(replace(choice,coverage_budget=b.states_checked))
    _,bounded=run(replace(choice,coverage_quotient=True,coverage_budget=b.states_checked))
    assert {x.signature:x.state for x in bounded.signatures}=={x.signature:x.state for x in a.signatures}
    assert bounded.information==a.information
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in es)
