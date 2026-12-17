"""Full U01/B162/B179/B180/B178 owner court; not executed in controlled run."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,assess as abduct
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,Intervention,Design,assess
from B178_TEMPORAL_EXPERIMENT_RECEIVING import receive,verify,consolidate,extend,replay
from B165_STRUCTURAL_EXPERIENCE import Alignment
from test_B162_STRUCTURAL_ABDUCTION import setup
from test_B178_TEMPORAL_EXPERIMENT_RECEIVING import frame


def test_actual_typed_intervention_receiving_and_reopening():
    q,f,ad,_,rows=setup()
    def model(name,table):
        return dict(name=name,account='generated rival',
            variables=[dict(name='authority',meaning='hypothetical authority',domain=['guild','other']),
                       dict(name='stock',meaning='hypothetical stock',domain=[4,5])],
            equations=[dict(target='stock',parents=['authority'],table=table)])
    p=dict(reason='Opposed stock accounts',rivals=[
        model('dependent',[[['guild'],4],[['other'],5]]),
        model('opposed',[[['guild'],5],[['other'],4]])])
    bs=tuple(Binding(n,k,v,(canonical(x),),'qualified generated mapping')
             for n in ('dependent','opposed') for k,v,x in (
                 ('authority condition','authority','guild'),('stock condition','stock',4)))
    s=Scope(digest(p),digest(asdict(q)),bs,'independently qualified mapping')
    ad=(*ad,*bs,s);a=abduct(q,f,p,s,admitted=ad)
    acts=tuple(Action(n,'authority',canonical('guild'),'qualified intervention mapping') for n in ('dependent','opposed'))
    arm=Intervention('force guild',acts,'qualified intended override')
    d=Design(a.identity,(arm,),'matched background')
    ad=(*ad,*acts,arm,d);plan=assess(a,f,d,admitted=ad)
    results=[];frames=[]
    for i,(en,o) in enumerate(((True,True),(True,False),(False,True))):
        g,ga,rc=frame(plan,en,o,str(i))
        out=replace(rc.outcomes[0],predicted_probe='stock condition')
        rc=replace(rc,outcomes=(out,));ga=(*ga,out,rc)
        result=receive(plan,f,rc,g,baseline_admitted=ad,admitted=ga)
        assert verify(result,plan,f,g,baseline_admitted=ad,admitted=ga)==result
        frames.append((g,ga));results.append(result)
    assert results[0].surviving==('dependent',) and results[1].surviving==('opposed',)
    assert results[2].status=='ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED'
    rs=tuple(results);fs=tuple(frames)
    aligns=tuple(Alignment(plan.identity,tuple(r.identity for r in rs[:i]),'qualified same-unit alignment') for i in (1,2,3))
    h=(consolidate(plan,f,rs[:1],fs[:1],aligns[0],baseline_admitted=ad,admitted=aligns),)
    h=extend(h,plan,f,rs[:2],fs[:2],aligns[1],baseline_admitted=ad,admitted=aligns)
    assert h[-1].surviving==('dependent','opposed') and h[-1].readings[0][1]=='CONFLICTED'
    h=extend(h,plan,f,rs,fs,aligns[2],baseline_admitted=ad,admitted=aligns)
    assert h[-1].status=='ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED'
    assert replay(h,plan,f,rs,fs,baseline_admitted=ad,admitted=aligns)==h[-1]
    with pytest.raises(ScienceHold):replay(h,plan,f,rs,fs,baseline_admitted=tuple(x for x in ad if x!=acts[0]),admitted=aligns)
