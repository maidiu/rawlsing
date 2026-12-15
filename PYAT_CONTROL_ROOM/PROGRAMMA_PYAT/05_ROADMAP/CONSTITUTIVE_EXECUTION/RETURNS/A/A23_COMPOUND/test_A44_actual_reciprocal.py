"""Actual generated cold panels -> guarded hypothetical dates -> reciprocal learning.

Dates and participant requirements are independently authored test premises,
not measured longitudinal histories. I07 test authorities do not authorize
original sources, respondent transport, or an actor.
"""
from dataclasses import replace
import pytest
from mastra.field import Field, Activity, Record
from mastra.participation import Correspondence, Participation, PracticeAnalogy
from mastra.families import Held, match
from C35_TARGET_FAMILY import bind_native, capture, Clock
from C41_PRACTICE_CHANGE import (Arm, AxisMap, Premise, DiscoverySpec, OriginSpec,
    Identity, Menu, prepare_learned, read_learned)
from test_D17_native_target_family import source, premise, relation_bundle
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_source_relations import SourceRelationResolver, SourceRelationError


def test_actual_reciprocal_qualified_retained_learning(tmp_path):
    left,l,le=source(tmp_path/'left','ALIGNED')
    right,r,re=source(tmp_path/'right','OPPOSED')
    sources=(left,right);studies={'left':left,'right':right}
    domain=tuple(canonical_json(str(i)) for i in (0,1))
    base=premise(studies,32)
    targets=[]; fields=[]; arms=[]; plans=[]; admitted=[]; resolvers=[]
    for i,required in enumerate((domain[1],domain[0])):
        # Identity coding for learned profiles; only the comparative view
        # recodes to binary numbers. Each receiving frame/clock is explicit.
        b=replace(base.basis,time='modeled date '+str(i),frame=('modeled date '+str(i),32))
        axes=tuple(replace(a,states=domain) if a.name in ('A','B') else a for a in base.axes)
        ss=tuple(replace(s,maps=tuple(replace(m,values=tuple((v,v) for v in domain)) for m in s.maps),
                         clock=Clock(s.snapshot.basis.time,b.time,'independently stipulated test clock')) for s in base.sources)
        p=replace(base,basis=b,axes=axes,sources=ss)
        kw,_,_=relation_bundle(p,(l,r));current=[kw['resolver']()];resolvers.append(current)
        kw['resolver']=lambda current=current:current[0]
        target,_=bind_native(studies,p,**kw);targets.append(target)
        f=Field('modeled site',str(i),2,{},(Activity('work',1,('worker',),'independent test record'),))
        fields.append(f)
        record=Record(f.scope,1,(('work',True),),'independently fixed practice occurrence')
        model=Correspondence(b,f.scope,(('A',target.refs['A'],target.meanings['A']),),
            (Participation('work','worker',match(A=required),'independently stipulated worker requirement'),),
            'separate recorded-participant premise, not survey observation')
        mapping=(AxisMap('left',((0,0),(1,1)),'modeled subset'),*(AxisMap(k,tuple(zip(domain,(0,1))),'explicit binary recoding') for k in ('A','B')))
        arms.append(Arm(capture(target),record,model,i,mapping,'modeled comparison'))
        admitted.extend((p,record,model));row=[]
        for j,s in enumerate(sources):
            panel=('Y','P');a=PracticeAnalogy(panel,s.panels[panel].receipt.ref,tuple(s.meanings[k] for k in panel),
                'P',(('Y','A',target.refs['A'],target.meanings['A']),),b,f.scope,(('work','worker'),),
                'independently admitted hypothetical Y-to-A transfer')
            spec=DiscoverySpec(a,2);origin=OriginSpec(j,spec);row.append(origin);admitted.extend((a,spec,origin))
        plans.append(tuple(row))
    p=Premise(tuple(arms),'explicit modeled dates and local requirements; no linked respondents')
    admitted.append(p)
    prepared,discoveries=prepare_learned(sources,targets,fields,p,tuple(plans),admitted=admitted)
    assert len(discoveries)==4 and tuple(map(len,prepared.candidates))==(2,2)
    identities=tuple(Identity(a.name,b.name,'SAME' if i==j else 'DISTINCT','independently stipulated correspondence of origin conditions')
                    for i,a in enumerate(prepared.candidates[0]) for j,b in enumerate(prepared.candidates[1]))
    menu=Menu(p,prepared.candidates,identities,'both origins tested at both hypothetical dates')
    ad=(*admitted,prepared,menu,*identities,*(c for row in prepared.candidates for c in row),
        *(c.model for row in prepared.candidates for c in row))
    result,latest=read_learned(sources,targets,fields,prepared,menu,admitted=ad)
    assert len(latest)==4 and len(result.alternatives)==1
    assert result.disposition=='RULE_CHANGE_REQUIRED_WITHIN_ADMITTED_MENU'
    assert result.alternatives[0].pair==(prepared.candidates[0][0].name,prepared.candidates[1][1].name)
    assert all(s.calls==0 for s in sources) and not le['path'].exists() and not re['path'].exists()
    resolvers[1][0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises(SourceRelationError):
        read_learned(sources,targets,fields,prepared,menu,admitted=ad)
