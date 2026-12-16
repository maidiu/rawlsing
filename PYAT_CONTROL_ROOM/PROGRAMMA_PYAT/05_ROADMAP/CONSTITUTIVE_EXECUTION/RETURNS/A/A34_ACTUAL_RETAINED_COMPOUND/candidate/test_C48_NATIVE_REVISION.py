"""C48: retained reciprocal learning, independently admitted modeled answer.
Actual generated source products calibrate two hypothetical dated frames.
The answer is a separately authored test record, not measured person data.
"""
from dataclasses import replace
import pytest
from test_D17_native_target_family import source, premise, relation_bundle
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_source_relations import (
    SourceRelationResolver, SourceRelationAuthorizationError, SourceRelationIntegrityError)
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from mastra.families import Held, match
from mastra.field import Field, Activity, Record
from mastra.participation import Correspondence, Participation, PracticeAnalogy
from C35_TARGET_FAMILY import bind_native, capture
from C41_PRACTICE_CHANGE import (Arm, AxisMap, Premise, Pattern, DiscoverySpec,
    OriginSpec, Identity, Menu, prepare_learned, read_learned, ParticipantOffer,
    IndependentAnswer, revise_learned, Continuation, project_learned_courses)


def native_context(tmp_path,*,with_courses=False,earlier_target_count=32):
    left,l,le=source(tmp_path/'l','ALIGNED')
    right,r,re=source(tmp_path/'r','OPPOSED')
    sources=(left,right); local={'left':left,'right':right}; refs=(l,r)
    assert l!=r and all(not e['path'].exists() for e in (le,re))
    assert all(s.calls==0 for s in sources)
    code=tuple((canonical_json(str(v)),v) for v in (0,1))
    states=tuple(x for x,_ in code)
    base=premise(local,32)
    arms=[]; fields=[]; families=[]; rows=[]; admitted=[]; resolvers=[]
    for tick in (1,2):
        # Distinct hypothetical target frames, identical actual calibration.
        # Keep canonical source codes for owner's exact discovery alignment.
        b=replace(base.basis,time=f'modeled date {tick}',frame=(f'C48-target-{tick}',earlier_target_count if tick==1 else 32))
        axes=tuple(replace(a,states=states) if a.name in ('A','B') else a for a in base.axes)
        ss=tuple(replace(s,maps=tuple(replace(m,values=tuple((x,x) for x in states))
                                        for m in s.maps),clock=replace(s.clock,target_time=b.time))
                 for s in base.sources)
        p=replace(base,basis=b,axes=axes,sources=ss,
                  warrant=f'explicit hypothetical calibration at date {tick}; no observed historical cohort')
        kw,_,_=relation_bundle(p,refs)
        current=[kw['resolver']()]; resolvers.append(current)
        f,receipt=bind_native(local,p,**dict(kw,resolver=lambda c=current:c[0]))
        assert receipt.operation_kind=='ESTIMAND_COMPOSITION'
        activities=(Activity('work',tick,('p',),'test material practice'),)
        if with_courses and tick==2:
            activities+= (Activity('train',3,('p','firm'),'independently supplied training opportunity',uses={'hour':1},veto=('firm',)),
                          Activity('care',3,('p',),'independently supplied care opportunity',uses={'hour':1}))
        field=Field('C48-site',str(tick),3 if with_courses and tick==2 else tick,
                    {'hour':1} if with_courses and tick==2 else {},activities)
        record=Record(field.scope,tick,(('work',True),),'independent generated work record')
        model=Correspondence(b,field.scope,tuple((k,f.refs[k],f.meanings[k]) for k in (('left','A') if tick==1 else ('A',))),
            (Participation('work','p',match(left=1,A=states[1]) if tick==1 else match(A=states[1]),
                           'independent test-only practice-position correspondence'),),
            'hypothetical roster, not source respondent assignment')
        mapping=(AxisMap('left',((0,0),(1,1)),'hypothetical position coding'),
                 AxisMap('A',code,'modeled practice code'),AxisMap('B',code,'modeled report code'))
        arms.append(Arm(capture(f),record,model,tick,mapping,'independent modeled date'))
        fields.append(field); families.append(f); admitted.extend((p,record,model))
        row=[]
        for i,s in enumerate(sources):
            panel=('Y','P')
            a=PracticeAnalogy(panel,s.panels[panel].receipt.ref,tuple(s.meanings[k] for k in panel),
                'Y',(('P','B',f.refs['B'],f.meanings['B']),),b,field.scope,
                (('work','p'),),'explicit test-only transfer of observed response rule')
            spec=DiscoverySpec(a,1); x=OriginSpec(i,spec)
            row.append(x); admitted.extend((a,spec,x))
        rows.append(tuple(row))
    q=Premise(tuple(arms),'separately modeled historical alternatives under same retained calibration')
    admitted.append(q)
    prep,ds=prepare_learned(sources,families,fields,q,tuple(rows),admitted=admitted)
    assert len(ds)==4 and tuple(map(len,prep.candidates))==(2,2)
    for row in prep.candidates:
        assert tuple(c.model.links[0].profile.cells for c in row)==(
            frozenset({(states[1],)}),frozenset({(states[0],)}))
    identities=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT',
                       'test-only independently admitted identity of transferred hypotheses')
                     for i,a in enumerate(prep.candidates[0]) for j,b in enumerate(prep.candidates[1]))
    menu=Menu(q,prep.candidates,identities,'reciprocal test against independently modeled practice roster')
    admitted.extend((prep,menu,*identities))
    admitted.extend(c for row in prep.candidates for c in row)
    admitted.extend(c.model for row in prep.candidates for c in row)
    # With the second material roster unclassified by membership, both
    # transferred hypotheses remain possible under the same calibration.
    probe=ParticipantOffer(1,'p',('B',),'test-only independent local record capability')
    positive=IndependentAnswer(q,probe,'ACTIVE_PROFILE',(states[1],),
                               'test:independent-positive','test-only exact record')
    negative=replace(positive,values=(states[0],),receipt='test:independent-negative')
    admitted.extend((probe,positive,negative))
    return sources, families, fields, prep, menu, admitted, probe, positive, negative, (le,re), resolvers


def test_native_retained_answer_revision(tmp_path):
    sources,families,fields,prep,menu,admitted,probe,positive,negative,(le,re),resolvers=native_context(tmp_path)
    before,latest=read_learned(sources,families,fields,prep,menu,admitted=admitted,offers=(probe,))
    assert len(latest)==4 and {w.identity for w in before.alternatives}=={'SAME','DISTINCT'}
    assert before.packages==((probe,),)
    different=revise_learned(sources,families,fields,prep,menu,admitted=admitted,
                             offers=(probe,),new_answers=(negative,))
    same=revise_learned(sources,families,fields,prep,menu,admitted=admitted,
                        offers=(probe,),new_answers=(positive,))
    assert different.after.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert same.after.disposition=='SAME_RULE_COMPATIBLE'
    assert len(different.after.alternatives)==len(same.after.alternatives)==1
    assert different.after.alternatives[0].comparison.pattern==Pattern(False,False,False,False,False)
    assert same.after.alternatives[0].comparison.pattern==Pattern(False,False,False,False,False)
    assert different.after.menu==same.after.menu==menu
    assert different.after.answers==(negative,) and same.after.answers==(positive,)
    assert different.eliminated==same.retained and same.eliminated==different.retained
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in (le,re))
    resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        revise_learned(sources,families,fields,prep,menu,admitted=admitted,new_answers=(negative,))


def test_native_retained_answer_to_future_courses(tmp_path):
    from time import perf_counter
    t=perf_counter()
    sources,families,fields,prep,menu,admitted,probe,positive,negative,(le,re),resolvers=native_context(tmp_path,with_courses=True)
    q=menu.premise;later=q.arms[1];f=families[1];states=tuple(canonical_json(str(v)) for v in (0,1))
    def course(activity,value,withdrawn=()):
        model=replace(later.model,axes=(('B',f.refs['B'],f.meanings['B']),),
                      links=(Participation(activity,'p',match(B=states[value]),'independently admitted prospective profile'),))
        return Continuation(q,model,(activity,),withdrawn,'explicit test-only fixed profile across cut','independently admitted future activity')
    train=course('train',0);care=course('care',1);blocked=replace(train,withdrawn=('firm',))
    # Joint demand is impossible by material capacity alone. Same B profile
    # across both demanded activities avoids an artificial profile conflict.
    bothmodel=replace(train.model,links=(*train.model.links,Participation('care','p',match(B=states[0]),'independent joint route profile')))
    both=replace(train,model=bothmodel,demand=('train','care'))
    admitted=(*admitted,train,care,blocked,both,train.model,care.model,bothmodel)
    before=project_learned_courses(sources,families,fields,prep,menu,(train,care,both),admitted=admitted)
    assert {a.identity for a in before.historical.alternatives}=={'SAME','DISTINCT'}
    assert tuple(c.state for c in before.courses)==('POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES','POSSIBLE_FOR_SOME_EXPLANATORY_SIGNATURES','NO_COMPATIBLE_CONTINUATION')
    assert {a.identity for a in before.courses[0].research.alternatives}=={'DISTINCT'}
    assert {a.identity for a in before.courses[1].research.alternatives}=={'SAME'}
    revised=project_learned_courses(sources,families,fields,prep,menu,(train,care,blocked),admitted=admitted,answers=(negative,))
    assert revised.historical.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert revised.historical.answers==(negative,) and revised.historical.menu==before.historical.menu==menu
    assert tuple(c.state for c in revised.courses)==('POSSIBLE_FOR_EACH_EXPLANATORY_SIGNATURE','NO_COMPATIBLE_CONTINUATION','NO_COMPATIBLE_CONTINUATION')
    for c in (before.courses[0],before.courses[1],revised.courses[0]):
        for alt in c.research.alternatives:
            w=alt.comparison
            assert w.arms[1][1].occurred=={'work'}
            assert c.course.demand[0] in w.continuation.route.activities
            assert dict(w.continuation.assignment)['p']==w.arms[1][2]['p']
    assert all(s.calls==0 for s in sources) and all(not e['path'].exists() for e in (le,re))
    print('C50 actual retained history-to-course',tuple(c.state for c in before.courses),tuple(c.state for c in revised.courses),'new calls',sum(s.calls for s in sources),'seconds',round(perf_counter()-t,3),flush=True)
