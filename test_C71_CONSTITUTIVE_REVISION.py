from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C68_CONSTITUTIVE_INQUIRY import questions
from C71_CONSTITUTIVE_REVISION import PhaseAnswer, AnswerBatch, prepare, receive, consequence
from test_C68_CONSTITUTIVE_INQUIRY import fixture


def test_observation_to_revised_actual_consequences():
    pytest.importorskip('z3'); pytest.importorskip('mastra.field')
    q,s,a,ad=fixture();plan=questions(q,s,(a,),admitted=ad);ad=(*ad,plan)
    debit=PhaseAnswer('solo','after_debit',2,'phase debit observation','independent witness')
    close=PhaseAnswer('solo','closing',2,'phase closing observation','independent witness')
    def stage(answers,ad,prior=None):
        b=AnswerBatch(plan,answers,'cumulative independent answers');ad=(*ad,*answers,b)
        p=prepare(b,admitted=ad);ad=(*ad,p,*p.rows)
        r=receive(p,admitted=ad,prior=prior);return r,(*ad,r,r.after)
    first,ad=stage((debit,),ad)
    assert len(first.after.alternatives)==3 and not first.complete_packages
    second,ad=stage((debit,close),ad,first)
    assert len(second.after.alternatives)==1 and second.complete_packages==plan.packages
    assert len(second.prepared.rows)==1 and second.prepared.rows[0].closing==2
    read=consequence(second,admitted=ad)
    assert read.state=='DETERMINATE_CONSEQUENCE' and len(read.cases)==1
    with pytest.raises(DiscoveryHold,match='omitted'):stage((close,),ad,first)
    with pytest.raises(DiscoveryHold):receive(second.prepared,admitted=tuple(x for x in ad if x!=close))
    impossible,ad=stage((debit,replace(close,value=1)),ad,first)
    assert impossible.after.state=='INCONSISTENT_WITHIN_BOUNDS'
    assert consequence(impossible,admitted=ad).state=='NO_COMPATIBLE_CONSTITUTION'
    missing,ad=stage((replace(close,value=None),),ad)
    assert missing.unavailable==(('solo','closing'),) and missing.after.alternatives==q.alternatives
