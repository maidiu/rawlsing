"""Actual generated retained sources and current exact I07 composition guard.
The issuer below is test-only; the target cohort remains hypothetical.
"""
from dataclasses import asdict,replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire
from mastra.test_cycle import study
from mastra.families import Basis,Bound,Held,match
from C35_TARGET_FAMILY import Axis,Map,Clock,Source,Premise,TargetFamily,capture,bind_native
from C36_PROFILE_CONDITIONS import Condition,restrict
from C31_HORIZON_PARTICIPATION import describe,secure
from test_C31_HORIZON_PARTICIPATION import fixture as horizon
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_source_relations import SourceRelationResolver,SourceRelationAuthorizationError,SourceRelationIntegrityError
from rawlsing_next.tests.test_pre553_source_relations import _authority,_relation,_semantic_material,_overlap_material,_composition_material,BASE_EFFECTIVE

USE='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW'
OP='I07_ESTIMAND_COMPOSITION'


def sources(tmp_path):
    es={}; studies={}
    for name,mode,k in [('L','ALIGNED','Y'),('R','OPPOSED','P')]:
        d=tmp_path/name;d.mkdir();e=acquire(d,mode);s=study(e);s.learn((k,));e['path'].unlink()
        es[name]=e;studies[name]=s
    b=Basis('hypothetical target','period','modeled counts','explicit coverage',('A38-test-target',32))
    axes=tuple(Axis(k,k,'qualified '+k,(0,1)) for k in ('A','B','left','right'))
    ss=[]
    for n,m,a,k in [('L','left','A','Y'),('R','right','B','P')]:
        snap=capture(studies[n]);ss.append(Source(n,snap,m,(Map(k,a,tuple((canonical_json(str(v)),v) for v in (0,1)),'test explicit recoding'),),'test coverage',Clock(snap.basis.time,b.time,'test clock map')))
    p=Premise(b,axes,tuple(ss),(), 'test hypothetical target, no respondent linkage')
    return es,studies,p,tuple(es[n]['src']['universe'].ref for n in ('L','R'))


def bundle(p,refs):
    scope=asdict(p);common=dict(sources=refs,operation_scope=scope,target_use=USE)
    so='I07_SOURCE_SEMANTIC_EQUIVALENCE';oo='I07_OVERLAP_NON_DUPLICATION'
    a=_authority('A38-sem','SOURCE_EQUIVALENCE',so,**common)
    b=_authority('A38-overlap','SOURCE_UNIVERSE_RELATION',oo,**common)
    c=_authority('A38-composition','SOURCE_COMPOSITION_POOLING',OP,**common)
    sem=_relation('SOURCE_SEMANTIC_EQUIVALENCE',a,so,_semantic_material('A38-test'),**common)
    ov=_relation('OVERLAP_NON_DUPLICATION',b,oo,dict(_overlap_material('A38-test'),overlap_state='MODELED_OVERLAP_UNRESOLVED'),**common)
    comp=_relation('ESTIMAND_COMPOSITION',c,OP,_composition_material(sem.ref,ov.ref,'A38-test'),**common)
    current=[SourceRelationResolver(relations=(sem,ov,comp),authority_registry=AuthorityRegistry((a,b,c)))]
    return current,dict(resolver=lambda:current[0],source_refs=refs,semantic_ref=sem.ref,overlap_ref=ov.ref,composition_ref=comp.ref,effective_scope=BASE_EFFECTIVE,composition_operation=OP)


def test_actual_retained_target_authority_and_policy(tmp_path):
    es,s,p,refs=sources(tmp_path); current,kw=bundle(p,refs)
    with pytest.raises(Held,match='I07'):TargetFamily(s,p,admitted=(p,))
    with pytest.raises(Held,match='supplier'):bind_native(s,p,admitted=(p,),**dict(kw,resolver=current[0]))
    with pytest.raises(Held,match='identity'):bind_native(s,p,admitted=(p,),**dict(kw,source_refs=refs[::-1]))
    f,receipt=bind_native(s,p,admitted=(p,),**kw)
    assert receipt.operation_kind=='ESTIMAND_COMPOSITION' and receipt.target_use==USE
    assert set(receipt.source_universe_refs)==set(refs)
    _,arms,policy,ad=horizon(study=f)
    args=dict(minimum=1,offers=(('A','B'),('left','right')),robust_budget=8)
    demands={'service':(('a',),('b',))}
    result=secure(f,arms,policy,demands,admitted=ad,**args)
    assert result.material.guaranteed_same==1 and result.conclusion=='DEPENDS_ON_COHORT'
    cs=[];models=[]
    for j in arms:
        pair=tuple(Condition(j.field.scope,act,'p',source.name,source.snapshot,match(**{k:canonical_json('1')}),True,'test explicit local profile') for act,source,k in zip(('a','b'),p.sources,('Y','P')))
        cs.extend(pair);models.append(restrict(f,j,pair,admitted=(*ad,p,*pair)))
    q=replace(policy,arms=tuple(describe(j,m) for j,m in zip(arms,models)))
    conditioned=secure(f,arms,q,demands,admitted=(*ad,q,*models,*cs),prospective=tuple(models),**args)
    assert conditioned.history==result.history and conditioned.material==result.material
    assert conditioned.conclusion=='DEPENDS_ON_COHORT'
    assert all(v.calls==0 for v in s.values()) and all(not e['path'].exists() for e in es.values())
    original=current[0];current[0]=SourceRelationResolver(relations=(),authority_registry=AuthorityRegistry(()))
    with pytest.raises((SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        f.evidence()
    current[0]=original
    s['L'].meanings['Y']=replace(s['L'].meanings['Y'],edition='changed')
    with pytest.raises(Held,match='changed source'):f.evidence()
