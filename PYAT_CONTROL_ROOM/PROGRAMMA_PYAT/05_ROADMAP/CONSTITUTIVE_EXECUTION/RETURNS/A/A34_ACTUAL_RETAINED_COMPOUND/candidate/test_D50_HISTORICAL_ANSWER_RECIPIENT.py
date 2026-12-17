"""Actual retained source -> admitted historical answer -> same C70/C6 recipient."""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import Opportunity,Schedule,DiscoveryHold
from C69_CONTROL_CONSTITUTION import Decision,GateBinding,Constitution
from C71_CONSTITUTIVE_REVISION import PhaseAnswer
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent
from C83_HISTORICAL_INQUIRY import plan
from C84_HISTORICAL_REVISION import FilingAnswer,AnswerBatch,prepare as prepare_revision,receive
from C70_CONSTITUTIVE_RECIPIENT import prepare,read,C6Intent
from test_C83_HISTORICAL_INQUIRY import inputs
from test_C70_CONSTITUTIVE_RECIPIENT import intent
from test_actual_retained_compound import fixture
from mastra import recipient as r
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA,HELD_WORLD_STATE


def test_actual_evidence_revises_retained_historical_recipient(tmp_path):
    # Independent generated source; no joint linkage of survey respondents
    # to these independently constructed hypothetical historical institutions.
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding;calls=s.calls
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0')))).ref
    inquiry,ad=inputs();h=replace(inquiry.formation.intent,epochs=inquiry.formation.intent.epochs[:2]);ad=(*ad,h)
    history=discover_history(h,admitted=ad);inquiry=replace(inquiry,formation=history);ad=(*ad,history,inquiry)
    p=plan(inquiry,admitted=ad);ad=(*ad,p);assert history.path_count==36
    # Each terminal material/gate operand must be rederived from its exact
    # dated evidence and independently admitted before recipient use.
    def root(formation,ad,withdrawn=()):
        material,gates=formation.discoveries[-1];premise=material.premise
        work=Opportunity('work-6','work',6,('worker','firm'),(),'independent prospective work')
        care=Opportunity('care-7','care',7,('worker','child'),(),'independent prospective care')
        schedule=Schedule(premise,'prospective',(('care-hours',0),),(work,care),'independent terminal stock')
        b=GateBinding(gates[0],work.key,5,'office','independently warranted prospective authorization')
        c=Constitution(material,schedule,(b,),'independent modeled product')
        t=TerminalIntent(formation,c,'separately admitted terminal historical carry')
        i=intent(t,q.ref,f.receipt.ref,sl,withdrawn=withdrawn)
        ad=(*ad,formation,material,*gates,work,care,schedule,b,c,t,i)
        out=prepare(s,f,i,admitted=ad);return out,(*ad,out)
    before,ad= root(history,ad,('firm',))
    original=read(s,f,before,admitted=ad)
    assert len(original.cases)==36 and len({c.law for c in original.cases})==1
    assert {c.material.state for c in original.cases}=={'FEASIBLE','BLOCKED_IN_MODEL'}
    row=inquiry.phases[0].ledger
    debit=PhaseAnswer(row.key,'after_debit',2,'independent dated phase','exact generated observation')
    close=PhaseAnswer(row.key,'closing',2,'independent dated closing','exact generated observation')
    gate=h.epochs[-1].gates[0].premise
    decisions=tuple(Decision('found-'+a.available[0],gate,2,a.available,False,'independent generated archival ruling','complete availability census') for a in inquiry.filings)
    answers=tuple(FilingAnswer(a,d,'independent archival receipt','modeled archive response') for a,d in zip(inquiry.filings,decisions))
    b=AnswerBatch(p,(debit,close),answers,'joint independent dated observations');ad=(*ad,debit,close,*decisions,*answers,b)
    staged=prepare_revision(b,admitted=ad);ad=(*ad,staged,*staged.derived,*(v for _,v in staged.rows))
    revised=receive(staged,admitted=ad);ad=(*ad,revised,revised.after)
    assert revised.after.path_count==1 and revised.contraction=='STRICT_PATH_CONTRACTION'
    final,ad=root(revised.after,ad,('firm',));after=read(s,f,final,admitted=ad)
    assert len(after.cases)==1 and after.cases[0].material.state=='BLOCKED_IN_MODEL'
    assert after.cases[0].law==original.cases[0].law
    assert history.path_count==36 and row.closing is None
    # Independently warrant the unwithdrawn scenario. Keep source law equal;
    # C6 packet is an existing nonissuing context, never an actor transition.
    normal,ad=root(revised.after,ad)
    for entrance in (ENTRY_PARENT,ENTRY_NADIA):
        spec=C6Intent(normal,entrance,'revised-history',0)
        result=read(s,f,normal,admitted=(*ad,spec),c6=spec);c,=result.cases
        assert c.material.state=='FEASIBLE' and c.law==after.cases[0].law and c.origins
        assert c.provision.entrances
        for packet,world in c.provision.entrances:
            assert packet.material()['actor_state_transition'] is None and world.step['state']==HELD_WORLD_STATE
    assert s.calls==calls and not e.e['path'].exists()
    with pytest.raises(DiscoveryHold):read(s,f,final,admitted=tuple(x for x in ad if x!=staged.rows[0][1]))
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,final,admitted=ad)
    print('HISTORICAL ANSWER',history.path_count,'->',revised.after.path_count,'material before/after',len(original.cases),len(after.cases),'source calls',calls)
