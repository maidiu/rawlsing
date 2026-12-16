"""Actual retained generated products, cold replay and C55 future restriction.
No observed historical respondent linkage or operative world issuance.
"""
from dataclasses import replace
import gc,json,weakref
from time import perf_counter
import pytest
import test_C48_NATIVE_REVISION as fixture
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held,match
from mastra.participation import Participation
from study_reentry import start,attach_step,learn_step,recipe,resume
from test_actual_retained_compound import reopen
from rawlsing_next.pre553_empirical_objects import exact_ref,canonical_json,semantic_hash
from rawlsing_next.pre553_source_relations import SourceRelationResolver,SourceRelationAuthorizationError,SourceRelationIntegrityError
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from C41_PRACTICE_CHANGE import Continuation,ContinuationChoice,project_learned_courses,CourseContextScope,CourseContextInput,read_modeled_course_context
from C55_MATERIAL_OVERLAY import FutureChange,FutureOverlay


def cold_source(tmp,mode):
    tmp.mkdir();e=acquire(tmp,mode);s=study(e);initial=start(s)
    cold,_,_=issue_followup(e,targets=('Y','P'));s.acquired.append(cold)
    steps=[attach_step(cold),learn_step(s.learn(('Y','P')))];raw=recipe(s,initial,steps)
    obs=s.cold.read_s04(s.basis_ref).observation_scope.material()
    ref=exact_ref(obs['source_universe_ref']);e['path'].unlink()
    args=(reopen(s.cold,e['receipt']),s.basis_ref,dict(s.refs),dict(s.meanings),s.positions)
    products={cold._question_root():reopen(cold,e['receipt'])}
    old=weakref.ref(s);del s;gc.collect();assert old() is None
    r=resume(*args,products=products,receipt=raw,expected_hash=semantic_hash(json.loads(raw)))
    assert r.study.calls==0 and recipe(r.study,initial,steps)==raw
    assert r.historical_calls==0 and not e['path'].exists() # externally issued follow-up
    return r.study,ref,e


def test_retained_cold_sources_material_continuation(tmp_path,monkeypatch):
    t=perf_counter();monkeypatch.setattr(fixture,'source',cold_source)
    sources,families,fields,prep,menu,admitted,probe,positive,negative,es,resolvers=fixture.native_context(tmp_path,with_courses=True)
    q=menu.premise;later=q.arms[1];f=families[1];states=tuple(canonical_json(str(v)) for v in (0,1))
    def course(activity,value):
        model=replace(later.model,axes=(('B',f.refs['B'],f.meanings['B']),),links=(Participation(activity,'p',match(B=states[value]),'independently admitted prospective profile'),))
        return Continuation(q,model,(activity,),(),'test-only fixed profile across cut','independently admitted prospective activity')
    train=course('train',0);care=course('care',1)
    overlay=FutureOverlay(fields[1].scope,later.record.through,(FutureChange('train',True,(('hour',1),),'separately admitted modeled extra training hour'),),'test-only independent prospective restriction')
    train2=replace(train,material=overlay);care2=replace(care,material=overlay)
    original=ContinuationChoice(q,(('train',train),('care',care)),'modeled open institution')
    restricted=ContinuationChoice(q,(('train',train2),('care',care2)),'modeled restricted institution')
    admitted=(*admitted,train,care,train.model,care.model,overlay,train2,care2,original,restricted)
    before=project_learned_courses(sources,families,fields,prep,menu,(original,restricted),admitted=admitted)
    assert {a.identity for a in before.historical.alternatives}=={'SAME','DISTINCT'}
    assert tuple(c.state for c in before.courses)==('POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES')
    assert {a.identity for a in before.courses[1].research.alternatives}=={'SAME'}
    for alt in before.courses[1].research.alternatives:
        assert alt.comparison.continuation.member=='care' and alt.comparison.arms[1][1].occurred=={'work'}
    denied=project_learned_courses(sources,families,fields,prep,menu,(original,restricted),admitted=admitted,answers=(negative,))
    assert denied.historical.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert tuple(c.state for c in denied.courses)==('POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','NO_COMPATIBLE_CONTINUATION')
    scope=CourseContextScope('D21 retained comparative future',menu,(('open',original),('restricted',restricted)),(positive,),prep)
    context=CourseContextInput(scope,families,fields,(*admitted,scope),sources)
    view=read_modeled_course_context(context)
    assert view['historical_disposition']=='SAME_RULE_COMPATIBLE'
    assert [c['state'] for c in view['courses']]==['POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE']*2
    assert view['courses'][1]['material_basis']['grade']=='INDEPENDENTLY_ADMITTED_MODELED_FUTURE_RESTRICTIONS'
    assert view['crosswalk'] is None and view['combined_route_eligibility'] is None and not view['operative_N9'] and not view['operative_N10W']
    assert 'assignment' not in repr(view) and view['route_probability'] is None
    assert fields[1].rules['train'].uses=={'hour':1} and later.record.decisions==(('work',True),)
    mixed=replace(restricted,courses=(('train',train2),('care',care)))
    with pytest.raises(Held,match='cannot vary independent material'):
        project_learned_courses(sources,families,fields,prep,menu,(mixed,),admitted=(*admitted,mixed))
    resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        read_modeled_course_context(context)
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in es)
    print('D21', [c.state for c in before.courses], [c.state for c in denied.courses], [c['state'] for c in view['courses']], 'zero acquisition after source retention; seconds',round(perf_counter()-t,3),flush=True)
