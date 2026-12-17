from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical,digest
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold
from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry,_probe
from B165_STRUCTURAL_EXPERIENCE import Alignment
from B170_TEMPORAL_QUOTIENT import abduct
from B177_TEMPORAL_INTERVENTIONS import assess
from B178_TEMPORAL_EXPERIMENT_RECEIVING import Enactment,Outcome,Receipt,receive,verify,consolidate,extend,replay
from test_B169_TEMPORAL_MECHANISMS import fixture
from test_B177_TEMPORAL_INTERVENTIONS import design


def setup():
    q,f,ad,p,rows=fixture();f=f.revoke(rows[1].id);r=abduct(q,f,p,admitted=ad)
    d,extra=design(r,'t1','state','stock',2);ad=(*ad,*extra)
    return f,ad,assess(r,f,d,admitted=ad)


def frame(plan,enact,actual,tag):
    s=Source('qualified experimental account',tag,'experiment://'+tag,'pin','generated witness');e=Entity('worksite','experimental mill')
    lenses=tuple(Lens(s,e,k,(),'1844','', 'DOCUMENTED','qualified experimental coordinate') for k in ('enactment','outcome'))
    operands=tuple(Operand(l.predicate,'experiment proposition',(l,),True,'qualified functional record') for l in lenses)
    q=Inquiry('Were the intervention and outcome observed?',operands,'qualified experimental question')
    probes=tuple(Probe(l.predicate+' probe','qualified evidence of '+l.predicate,canonical(['eq',l.predicate,True]),'qualified reading') for l in lenses)
    st=StructuralInquiry(q,probes,'independent outcome inquiry')
    observations=tuple(observe(l.predicate,e,v,s,tag+l.predicate,at=l.at,mode=l.mode) for l,v in zip(lenses,(enact,actual)) if v is not None)
    b=Bundle('actual generated experimental record',s,observations);f=EvidenceFabric.empty().admit(b)
    ad=(s,*lenses,*operands,q,*probes,st,b)
    obs=_probe(st,f,ad);en=Enactment(0,probes[0].name,'qualified observed enactment correspondence');out=Outcome('p2',probes[1].name,'qualified observed alternative proposition correspondence')
    rc=Receipt(plan.identity,st,obs['snapshot'],digest(obs),(en,),(out,),'explicit matching of intervention unit and outcome to paired model')
    return f,(*ad,en,out,rc),rc


def test_independent_enactment_and_actual_outcome_contraction():
    baseline,ad,p=setup();f,fa,rc=frame(p,True,True,'first')
    r=receive(p,baseline,rc,f,baseline_admitted=ad,admitted=fa)
    assert r.surviving==('feedback',) and r.status=='ONE_REMAINING_WITHIN_DESIGN'
    assert [json.loads(x)['received_compatible'] for x in r.candidates]==[2,0]
    assert verify(r,p,baseline,f,baseline_admitted=ad,admitted=fa)==r
    for x in (rc,rc.enactments[0],rc.outcomes[0],f.history[0]):
        with pytest.raises(ScienceHold):receive(p,baseline,rc,f,baseline_admitted=ad,admitted=tuple(y for y in fa if y!=x))
    for en in (None,False):
        g,ga,z=frame(p,en,True,'unqualified '+str(en));r=receive(p,baseline,z,g,baseline_admitted=ad,admitted=ga)
        assert r.status=='ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED' and r.surviving==('feedback','stagnation')


def test_retained_alignment_conflicting_outcome_and_enactment_reopen():
    baseline,ad,p=setup();frames=[];results=[]
    for i,(en,o) in enumerate(((True,True),(True,False),(False,True))):
        f,fa,rc=frame(p,en,o,str(i));frames.append((f,fa));results.append(receive(p,baseline,rc,f,baseline_admitted=ad,admitted=fa))
    fs=tuple(frames);rs=tuple(results)
    aligns=tuple(Alignment(p.identity,tuple(r.identity for r in rs[:i]),'independent same-unit alignment') for i in (1,2,3))
    first=consolidate(p,baseline,rs[:1],fs[:1],aligns[0],baseline_admitted=ad,admitted=aligns)
    assert first.surviving==('feedback',)
    history=extend((first,),p,baseline,rs[:2],fs[:2],aligns[1],baseline_admitted=ad,admitted=aligns)
    assert history[-1].readings[0][1]=='CONFLICTED' and history[-1].surviving==('feedback','stagnation')
    history=extend(history,p,baseline,rs,fs,aligns[2],baseline_admitted=ad,admitted=aligns)
    assert history[-1].enacted[0][1]=='CONFLICTED' and history[-1].status=='ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED'
    assert replay(history,p,baseline,rs,fs,baseline_admitted=ad,admitted=aligns)==history[-1]
    with pytest.raises(ScienceHold):replay(history[1:],p,baseline,rs,fs,baseline_admitted=ad,admitted=aligns)
    with pytest.raises(ScienceHold):consolidate(p,baseline,rs,fs,aligns[-1],baseline_admitted=ad,admitted=())
    bad=replace(aligns[-1],results=aligns[-1].results[::-1])
    with pytest.raises(ScienceHold):consolidate(p,baseline,rs,fs,bad,baseline_admitted=ad,admitted=(bad,))
