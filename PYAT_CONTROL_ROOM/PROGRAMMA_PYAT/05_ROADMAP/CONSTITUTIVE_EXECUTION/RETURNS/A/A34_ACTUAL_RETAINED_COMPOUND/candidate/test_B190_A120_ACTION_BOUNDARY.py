"""Actual A120 canonical action boundary, not a simulated owner."""
from dataclasses import asdict
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,assess
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,Intervention,Design,assess as intervene,verify
from test_B189_ACTUAL_ABSTRACTION import fixture,evidence


def test_actual_a120_structural_intervention_reuses_natural_background():
    a,f,ad,*_=fixture(False)
    acts=tuple(Action(n,'x','2','qualified action') for n in ('same','reverse'))
    i=Intervention('force',acts,'qualified intervention');d=Design(a.identity,(i,),'same background');ad=(*ad,*acts,i,d)
    r=intervene(a,f,d,admitted=ad)
    assert verify(r,f,admitted=ad)==r
    rows=tuple(map(json.loads,r.candidates))
    assert [x['baseline_compatible'] for x in rows]==[2,2]
    for x in rows:
        assert len(x['paired_predictions'])==1
        v,av,n,w=x['paired_predictions'][0]
        assert dict(v)['probe x'] is True and dict(av)['probe x'] is False and n==2
    assert dict(rows[0]['paired_predictions'][0][1])['probe y'] is True
    assert dict(rows[1]['paired_predictions'][0][1])['probe y'] is False


def test_actual_a120_trajectory_intervention_keeps_persistent_natural_path():
    from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe
    from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry
    from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry
    from B169_TEMPORAL_MECHANISMS import Cut,Binding as Dated,TemporalInquiry
    from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,assess as trajectory
    from B183_COMMON_TRAJECTORY_INTERVENTIONS import Intervention as DatedAction,Design as DatedDesign,assess as paired,verify as replay
    s=Source('generated ledger','1','archive://trajectory','fixture','generated custodian');entity=Entity('institution','mill')
    cuts=tuple(Cut('t'+str(i),str(1900+i),'qualified ordered cut') for i in range(3))
    lenses=tuple(Lens(s,entity,'stock',(),c.at,'units','MEASURED','qualified reading') for c in cuts)
    operands=tuple(Operand('stock'+str(i),'stock at cut',(l,),True,'qualified functional quantity') for i,l in enumerate(lenses))
    q=Inquiry('Is stock persistent?',operands,'qualified generated inquiry')
    probes=tuple(Probe('p'+str(i),'dated stock',canonical(['eq',a.name,i+1]),'qualified proposition') for i,a in enumerate(operands))
    struct=StructuralInquiry(q,probes,'qualified structural inquiry')
    bindings=tuple(Dated(p.name,c.key,'qualified date') for p,c in zip(probes,cuts))
    t=TemporalInquiry(struct,cuts,bindings,'qualified ordered inquiry')
    b=Bundle('generated record',s,(observe('stock',entity,1,s,'first',at='1900',unit='units',mode='MEASURED'),))
    f=EvidenceFabric.empty().admit(b);ad=(s,*cuts,*lenses,*operands,q,*probes,struct,*bindings,t,b)
    names=('persistent','varying');p=dict(reason='rivals',rivals=[dict(name=n,account='generated mechanism',variables=[dict(name='stock',meaning='hypothetical stock',domain=[1,2,3])],equations=[]) for n in names])
    pin=digest(asdict(t));bs=tuple(Binding(n,'p'+str(i),'stock',(str(i+1),),'qualified mapping') for n in names for i in range(3))
    scope=Scope(digest(p),pin,bs,'qualified scope');ps=(Persistence('persistent',('stock',),'qualified persistence'),Persistence('varying',(),'qualified variation'))
    ts=TrajectoryScope(pin,scope,ps,'qualified trajectory scope');ad=(*ad,*bs,scope,*ps,ts)
    a=trajectory(t,f,p,ts,admitted=ad)
    acts=tuple(Action(n,'stock','2','qualified local override') for n in names)
    i=DatedAction('force middle','t1',acts,'qualified intervention');d=DatedDesign(a.identity,(i,),'same natural path');ad=(*ad,*acts,i,d)
    r=paired(a,f,d,admitted=ad);assert replay(r,f,admitted=ad)==r
    x,y=map(json.loads,r.candidates);assert (x['baseline_compatible'],y['baseline_compatible'])==(1,9)
    v,av,n,w=x['paired_predictions'][0];assert dict(v)=={'p0':True,'p1':False,'p2':False}
    assert dict(av)=={'p0':True,'p1':True,'p2':False} and n==1
    assert all(dict(state)['stock']=='1' for _,state in w)
    assert all(dict(after)['p1'] and dict(before)['p2']==dict(after)['p2'] for before,after,_,_ in y['paired_predictions'])
