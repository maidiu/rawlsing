"""Actual retained source, separately modeled dated receiver; no original authority."""
from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import Basis, Bound, match, Held
from mastra.field import Field, Activity, Record
from mastra.participation import Correspondence, Participation, PracticeAnalogy
from C35_TARGET_FAMILY import capture
from C41_PRACTICE_CHANGE import Arm, AxisMap, Premise, DiscoverySpec, Menu, prepare_learned, read_learned
import test_B31_actual_retained_transfer as prior


def test_refinement_frontier_actual_retained_origin(tmp_path, monkeypatch):
    actual=prior.investigate_history
    acquired=[]
    def receive(*args,**kw):
        out=actual(*args,**kw)
        acquired.append((args,out))
        return out
    monkeypatch.setattr(prior,'investigate_history',receive)
    prior.test_actual_cold_retained_refinement_and_history(tmp_path,monkeypatch)
    ((source,_,_,analogy,_),_),=acquired
    from mastra.predict import cells
    from rawlsing_next.pre553_empirical_objects import canonical_json
    code=tuple((canonical_json(str(v)),v) for v in (0,1))
    states=tuple(k for k,_ in code)
    class Modeled:
        refs={k:k for k in 'XWZ'}
        meanings={k:'explicit modeled '+k for k in 'XWZ'}
        def __init__(self,i):
            self.basis=Basis('modeled'+str(i),str(i),'finite counts','independent modeled frame',(str(i),16))
        def _roles(self,axes):
            assert len(set(axes))==len(axes) and set(axes)<=set('XWZ')
        def evidence(self):
            return self.basis,{k:states for k in 'XWZ'},(Bound(self.basis,'independently stipulated all 111',match(**{k:states[1] for k in 'XWZ'}),F(1),F(1)),)
    studies=[];fields=[];arms=[];specs=[];ad=[]
    for i in (1,2):
        s=Modeled(i); f=Field('modeled',str(i),i,{},(Activity('work',i,('p',),'independent record'),))
        r=Record(f.scope,i,(('work',True),),'independent generated attendance')
        model=Correspondence(s.basis,f.scope,tuple((k,s.refs[k],s.meanings[k]) for k in 'XWZ'),(Participation('work','p',match(**{k:states[1] for k in 'XWZ'}),'modeled profile'),),'independent premise')
        a=replace(analogy,alignment=tuple((k,k,s.refs[k],s.meanings[k]) for k in 'XWZ'),basis=s.basis,scope=f.scope,participants=(('work','p'),))
        spec=DiscoverySpec(a,1,1)
        arm=Arm(capture(s),r,model,i,tuple(AxisMap(k,code,'explicit modeled coding') for k in 'XWZ'),'modeled date')
        studies.append(s);fields.append(f);arms.append(arm);specs.append(spec);ad.extend((r,model,a,spec))
    p=Premise(tuple(arms),'distinct hypothetical frames; same retained origin');ad.append(p)
    prep,ds=prepare_learned((source,source),studies,fields,p,specs,admitted=ad)
    assert prep.disposition=='REFINEMENT_FRONTIER_PARTIAL'
    assert all(d.refinement_status=='PARTIAL' and d.refinement_next for d in ds)
    assert all(r.conclusion=='CONTRADICTED' for d in ds for r in d.rivals)
    menu=Menu(p,prep.candidates,(),'explicit incomplete menu')
    with pytest.raises(Held,match='independent learned menu admission'):
        read_learned((source,source),studies,fields,prep,menu,admitted=(*ad,prep,menu))
    wider=tuple(replace(s,refinement_budget=4) for s in specs)
    full,ds=prepare_learned((source,source),studies,fields,p,wider,admitted=(*ad,*wider))
    assert full.disposition=='CANDIDATES_FOR_EXTERNAL_ADMISSION'
    assert all(d.refinement_status=='EXHAUSTED' and d.refinement_next is None for d in ds)
    assert all(any(r.predictors==tuple('XWZ') and r.conclusion=='REQUIRES_UNSEEN_PROFILE' for r in d.rivals) for d in ds)
    assert all(len(b)>len(a) for a,b in zip(prep.candidates,full.candidates))
    assert source.calls==0
