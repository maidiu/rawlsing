"""D18: actual guarded target-law information, using incumbent C31/36/38.
All source observations generated; the target and course are hypothetical.
No C6 packet is derived from target laws.
"""
from dataclasses import replace
import pytest
from mastra.field import Field, Activity, Record
from mastra.families import Held, match
from mastra.participation import Correspondence, Participation
from C26_INTERPENETRATION import Binding, Conjunction
from C30_JOINED_READER import assemble
from C31_HORIZON_PARTICIPATION import Premise, describe, secure
from C33_BLOCK_LAW import Information
from C35_TARGET_FAMILY import bind_native
from C36_PROFILE_CONDITIONS import Condition, restrict
from test_D17_native_target_family import source, premise, relation_bundle
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_source_relations import SourceRelationResolver, SourceRelationError


def test_actual_guarded_target_information(tmp_path):
    left,l,le=source(tmp_path/'left','ALIGNED')
    right,r,re=source(tmp_path/'right','OPPOSED')
    studies={'left':left,'right':right}
    # The two 16-member source subsets cannot overlap (opposed Y/P), so this
    # separately admitted modeled target has exactly two unobserved members.
    p=premise(studies,34);kw,_,_=relation_bundle(p,(l,r))
    current=[kw['resolver']()];kw['resolver']=lambda:current[0]
    f,receipt=bind_native(studies,p,**kw)
    b,dom,_=f.evidence();arms=[];models=[];conditions=[]
    for i in range(2):
        a=Field('work',str(i),3,{'hours':1},(
            Activity('entry',0,('p',),'arrival'),
            Activity('a',2,('p','firm'),'work permit',uses={'hours':1},veto=('firm',))))
        c=Field('care',str(i),3,{'time':1},(
            Activity('b',2,('p','bureau'),'care permit',uses={'time':1},veto=('bureau',)),))
        x=Binding(a.scope,(('hours','hour'),),(('entry','entry'),('a','a')),
                  (('p','p'),('firm','firm')),(),'shared resource')
        y=Binding(c.scope,(('time','hour'),),(('b','b'),),
                  (('p','p'),('bureau','bureau')),(),'shared resource')
        joint=Conjunction('joint',str(i),3,(x,y),'matched acts and one bearer')
        rec=Record(a.scope,0,(('entry',True),),'independent baseline')
        def model(field,act):
            axes=tuple((k,f.refs[k],f.meanings[k]) for k in ('left','right'))
            return Correspondence(b,field.scope,axes,(Participation(act,'p',match(left=0,right=0),
                    'independently stipulated target eligibility outside observed subsets'),),'hypothetical target')
        m,n=model(a,'a'),model(c,'b')
        j=assemble(f,(a,c),joint,((rec,()),(None,())),(m,n),admitted=(joint,x,y,rec,m,n));arms.append(j)
        cs=tuple(Condition(j.field.scope,k,'p','left',p.sources[0].snapshot,
                           match(Y=canonical_json(str(v))),False,'explicit mapped attribute, NOT source membership')
                 for k,v in [('a',1),('b',0)])
        conditions.extend(cs)
        models.append(restrict(f,j,cs,admitted=(p,j.correspondence,j.history.record,*cs)))
    offices=tuple((k,'office') for k in ('entry','a','b'))
    base=Premise(tuple(map(describe,arms)),b,offices,(),0,'matched acts','same bearer','fixed baseline reports')
    pp=replace(base,arms=tuple(describe(j,m) for j,m in zip(arms,models)))
    ad=(p,base,pp,*models,*conditions,*(a.correspondence for a in arms),*(a.history.record for a in arms))
    offers=(('A',),('B',),('left','right'))
    spec=Information(pp,tuple(('common',q) for q in offers),0,('office',),'hypothetical public baseline information')
    demands={'service':(('a',),('b',))}
    original=secure(f,arms,base,demands,minimum=1,admitted=ad,robust_budget=8)
    actual=secure(f,arms,pp,demands,minimum=1,admitted=(*ad,spec),prospective=tuple(models),
                  offers=offers,robust_budget=8,information=spec)
    assert actual.conclusion=='ALL_COHORTS' and actual.material.guaranteed_same==1
    assert original.robust.conclusion=='ONE_POLICY_ALL_COHORTS'
    assert actual.robust.conclusion=='NO_ONE_POLICY'
    assert actual.history==original.history
    assert replace(actual.material,strategies=())==replace(original.material,strategies=())
    assert set(actual.material.strategies)==set(original.material.strategies)
    assert tuple(z.offers for z in actual.information.minimal)==((('common',('A',)),),)
    # Exact A counts distinguish three classes: two unseen members may have
    # zero, one, or two positive values. B and membership alone cannot suffice.
    package=actual.information.minimal[0]
    assert len(package.classes)==3
    assert all(z.result.conclusion=='ONE_POLICY_ALL_COHORTS' for z in package.classes)
    assert actual.information.maximal_failures[0].offers==(('common',('B',)),('common',('left','right')))
    late=replace(spec,available_at=1)
    with pytest.raises(Held,match='unadmitted or late'):
        secure(f,arms,pp,demands,minimum=1,admitted=(*ad,late),prospective=tuple(models),offers=offers,robust_budget=8,information=late)
    assert not le['path'].exists() and not re['path'].exists()
    # A current I07 supplier change refuses the real next policy read.
    current[0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises(SourceRelationError):
        secure(f,arms,pp,demands,minimum=1,admitted=(*ad,spec),prospective=tuple(models),offers=offers,robust_budget=8,information=spec)
    print('D18',receipt.receipt_hash,'all-law feasibility, no one policy, minimal',package.offers,'classes',len(package.classes),flush=True)
