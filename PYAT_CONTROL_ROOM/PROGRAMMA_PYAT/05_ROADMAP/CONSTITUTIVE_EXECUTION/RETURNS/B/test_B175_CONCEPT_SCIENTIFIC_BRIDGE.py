from dataclasses import replace
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Bundle,observe
from UNIVERSAL_CONCEPT_FORMATION import induce_concepts
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold
from B175_CONCEPT_SCIENTIFIC_BRIDGE import Discovery,Case,Binding,Selection,prepare,receive
from B162_STRUCTURAL_ABDUCTION import abduct
from test_U03_UNIVERSAL_CONCEPT_FORMATION import base_fabric,find_concept,ROLE


def setup(conflict=False):
    f=base_fabric()
    if conflict:f=f.admit(Bundle('conflicting role',ROLE,(observe('role:kind',Entity('artifact','A'),'y',ROLE,'conflicting',at='t1',context={'period':'t1'},mode='DOCUMENTED'),)))
    ctx=(('period','"t1"'),);d=Discovery('artifact','t1',ctx);lattice=induce_concepts(f,'artifact',at='t1',context={'period':'t1'})
    concept=find_concept(lattice,(('role:kind','"x"'),));cases=tuple(Case(Entity('artifact',k),'t1',ctx,'independently selected case') for k in ('A','B','Z'))
    lenses=[];operands=[];bindings=[]
    for i,c in enumerate(cases):
        for j,p in enumerate(sorted({p for p,_ in concept.intent})):
            o=next(o for o in f.query() if o.predicate==p)
            lens=Lens(o.source,c.subject,p,ctx,'t1',o.unit,o.mode,'qualified coordinate');name=f'operand:{i}:{j}'
            a=Operand(name,'qualified role or property',(lens,),True,'qualified functional reading');b=Binding(c,p,name,'qualified attribute binding')
            lenses.append(lens);operands.append(a);bindings.append(b)
    q=Inquiry('Can the discovered observed role concept withstand independent evidence?',tuple(operands),'explicit comparative question')
    s=Selection((concept.id,),cases,tuple(bindings),'qualified scope comparison')
    ad=(*f.history,*(b.source for b in f.history),*cases,*lenses,*operands,*bindings,q,s)
    return f,d,lattice,s,q,ad


def test_actual_a116_incidence_is_not_negative_or_conflict_free_membership():
    f,d,l,s,q,ad=setup();p=prepare(f,d,l,s,q,admitted=ad)
    with pytest.raises(ScienceHold):receive(p,f,l,admitted=ad)
    ad=(*ad,*p.proposed.probes,p.proposed);r=receive(p,f,l,admitted=ad)
    assert [(raw,label) for _,_,_,raw,label in r['incidence']]==[(True,'SUPPORTED_ONLY'),(False,'COUNTERSUPPORTED_ONLY'),(False,'UNRESOLVED')]
    def rival(name,value):
        return dict(name=name,account='distinct conjecture',inputs=[],equations=[dict(name='out',meaning='proposed membership',expr=['const',value])],outputs={probe.name:'out' for probe in p.proposed.probes})
    a=abduct(p.proposed,f,dict(reason='testing mechanism',rivals=[rival('all',True),rival('none',False)]),admitted=ad)
    assert all('OBSERVATION_INCOMPATIBLE' in c for c in a.candidates)
    f,d,l,s,q,ad=setup(True);p=prepare(f,d,l,s,q,admitted=ad);r=receive(p,f,l,admitted=(*ad,*p.proposed.probes,p.proposed))
    assert r['incidence'][0][-2:]==(True,'CONFLICTED')


def test_exact_discovery_and_case_bindings_required():
    f,d,l,s,q,ad=setup();p=prepare(f,d,l,s,q,admitted=ad)
    for missing in (s,s.cases[0],s.bindings[0],f.history[0]):
        with pytest.raises(ScienceHold):prepare(f,d,l,s,q,admitted=tuple(x for x in ad if x!=missing))
    with pytest.raises(ScienceHold):prepare(f,d,replace(l,complete=False),s,q,admitted=ad)
    with pytest.raises(ScienceHold):prepare(f,replace(d,work_cap=1),l,s,q,admitted=ad)
    bad_lens=replace(q.operands[0].lenses[0],subject=s.cases[1].subject);bad_operand=replace(q.operands[0],lenses=(bad_lens,));bad=replace(q,operands=(bad_operand,*q.operands[1:]))
    with pytest.raises(ScienceHold,match='mixed'):prepare(f,d,l,s,bad,admitted=(*ad,bad_lens,bad_operand,bad))
