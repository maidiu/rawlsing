from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Decision
from C71_CONSTITUTIVE_REVISION import PhaseAnswer
from C83_HISTORICAL_INQUIRY import plan
from C84_HISTORICAL_REVISION import FilingAnswer,AnswerBatch,prepare,receive
from test_C83_HISTORICAL_INQUIRY import inputs,paths


def test_historical_answer_contracts_full_path_support_and_conserves_history():
    q,ad=inputs();p=plan(q,admitted=ad);ad=(*ad,p)
    row=q.phases[0].ledger
    debit=PhaseAnswer(row.key,'after_debit',2,'independent dated phase','exact observation')
    close=PhaseAnswer(row.key,'closing',2,'independent dated closing','exact observation')
    g=q.formation.intent.epochs[1].gates[0].premise
    decisions=tuple(Decision('found-'+a.available[0],g,2,a.available,False,'actual generated archived ruling','complete availability census') for a in q.filings)
    filings=tuple(FilingAnswer(a,d,'independent retrieval receipt','modeled archive response') for a,d in zip(q.filings,decisions))
    ad=(*ad,*decisions)
    def stage(phases,fs,ad,prior=None):
        b=AnswerBatch(p,phases,fs,'joint independent archival observations');ad=(*ad,b,*phases,*fs)
        r=prepare(b,admitted=ad);ad=(*ad,r,*r.derived,*(v for _,v in r.rows))
        x=receive(r,admitted=ad,prior=prior);return x,(*ad,x,x.after)
    first,ad=stage((debit,),(),ad)
    assert first.after.path_count==12 and first.contraction=='STRICT_PATH_CONTRACTION'
    second,ad=stage((debit,close),(),ad,first)
    assert second.after.path_count==4 and len(second.prepared.rows)==1
    third,ad=stage((debit,close),filings,ad,second)
    assert third.after.path_count==1 and third.complete_packages==p.packages
    assert dict(third.directions)=={'uses':(0,),'yields':(0,),'firm':(0,),'union':(0,)}
    assert all(a in b.ledgers for a in q.formation.intent.epochs[1].ledgers for b in (third.after.intent.epochs[1],))
    assert q.formation.path_count==36 and q.formation.intent.epochs[1].ledgers[-1].closing is None
    def states(f,path):return tuple(f.states[i][n[0]] for i,n in enumerate(path))
    old={states(q.formation,p) for p in paths(q.formation)}
    assert {states(third.after,p) for p in paths(third.after)}<=old
    with pytest.raises(DiscoveryHold,match='omitted'):stage((close,),filings,ad,first)
    with pytest.raises(DiscoveryHold):receive(third.prepared,admitted=tuple(x for x in ad if x!=decisions[0]))
    with pytest.raises(DiscoveryHold):receive(third.prepared,admitted=tuple(x for x in ad if x!=third.prepared.rows[0][1]))
    bad=replace(close,value=1)
    defeat,ad=stage((debit,bad),(),ad,first)
    assert defeat.contraction=='ALL_MODELED_HISTORIES_DEFEATED' and not defeat.directions
    missing=replace(filings[0],decision=None)
    held,ad=stage((),(missing,),ad)
    assert held.after==q.formation and held.contraction=='SAME_COMPLETE_PATH_SUPPORT'
    assert held.unavailable==((2,'filing','access',('firm',)),)
    answered,ad=stage((),filings,ad,held)
    assert answered.after.path_count==9
