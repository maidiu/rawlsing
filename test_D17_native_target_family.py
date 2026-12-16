"""D17: actual independently retained generated sources through native I07.
No production relation issuance, respondent linkage or target C6 permission.
"""
from dataclasses import asdict, replace
from fractions import Fraction as F
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.families import Basis, Bound, Held, Inconsistent, identify, match
from C35_TARGET_FAMILY import Axis, Map, Source, Clock, Premise, capture, bind_native
from rawlsing_next.pre553_empirical_objects import exact_ref, canonical_json
from rawlsing_next.pre553_empirical_authority import AuthorityRegistry
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_source_relations import SourceRelationResolver, SourceRelationAuthorizationError, SourceRelationIntegrityError
from rawlsing_next.tests.test_pre553_source_relations import _authority, _relation, _semantic_material, _overlap_material, _composition_material

USE='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW'
OPS=('I07_SOURCE_SEMANTIC_EQUIVALENCE','I07_OVERLAP_NON_DUPLICATION','I07_ESTIMAND_COMPOSITION')
KINDS=('SOURCE_SEMANTIC_EQUIVALENCE','OVERLAP_NON_DUPLICATION','ESTIMAND_COMPOSITION')


def source(tmp,mode):
    tmp.mkdir(); e=acquire(tmp,mode); s=study(e)
    cold,_,_=issue_followup(e,targets=('Y','P'))
    s.acquired.append(cold); s.learn(('Y','P'))
    obs=s.cold.read_s04(s.basis_ref).observation_scope.material()
    ref=exact_ref(obs['source_universe_ref']);e['path'].unlink()
    return s,ref,e


def premise(studies,n):
    b=Basis('fictional target','hypothetical clock','raw finite','explicit target convention',('target generated frame',n))
    axes=tuple(Axis(k,'target:'+k,'fixture: '+k,(0,1)) for k in ('A','B','left','right'))
    sources=[]
    for k,s in studies.items():
        snap=capture(s)
        maps=tuple(Map(a,t,tuple((canonical_json(str(v)),v) for v in (0,1)), 'test-only recoding') for a,t in [('Y','A'),('P','B')])
        sources.append(Source(k,snap,k,maps,'test-only subset membership premise',Clock(snap.basis.time,b.time,'test-only clock translation')))
    return Premise(b,axes,tuple(sources),(),'explicitly hypothetical target, not a pooled sample')


def relation_bundle(p,refs):
    scope=asdict(p);effective={'fixture':'D17_GENERATED_ONLY'}
    auth=tuple(_authority('D17-'+str(i)+'-'+str(p.basis.frame[1]),k,op,sources=refs,operation_scope=scope,target_use=USE) for i,(k,op) in enumerate(zip(('SOURCE_EQUIVALENCE','SOURCE_UNIVERSE_RELATION','SOURCE_COMPOSITION_POOLING'),OPS)))
    common=dict(sources=refs,operation_scope=scope,target_use=USE,effective_scope=effective,tag='D17')
    sem=_relation(KINDS[0],auth[0],OPS[0],_semantic_material('D17'),**common)
    # Do not assert actual disjointness. The overlap relation only warrants
    # the exact hypothetical treatment; the solver must discover consequences.
    overlap=_relation(KINDS[1],auth[1],OPS[1],dict(_overlap_material('D17'),overlap_state='HYPOTHETICAL_EXPLICIT_MEMBERSHIP_AXES'),**common)
    comp=_relation(KINDS[2],auth[2],OPS[2],_composition_material(sem.ref,overlap.ref,'D17'),**common)
    resolver=SourceRelationResolver(relations=(sem,overlap,comp),authority_registry=AuthorityRegistry(auth))
    return dict(admitted=(p,),resolver=lambda:resolver,source_refs=refs,semantic_ref=sem.ref,overlap_ref=overlap.ref,composition_ref=comp.ref,effective_scope=effective,composition_operation=OPS[2]),(sem,overlap,comp),auth


def test_actual_retained_i07_target_family(tmp_path):
    left,l,le=source(tmp_path/'l','ALIGNED');right,r,re=source(tmp_path/'r','OPPOSED')
    studies={'left':left,'right':right};refs=(l,r)
    assert l!=r and not le['path'].exists() and not re['path'].exists()
    p=premise(studies,32);kw,relations,auth=relation_bundle(p,refs)
    target,receipt=bind_native(studies,p,**kw)
    assert receipt.operation_kind=='ESTIMAND_COMPOSITION' and len(receipt.relation_refs)==3
    b,dom,bs=target.evidence()
    answer=identify(dom,b,bs,match(left=1,right=1));assert (answer.lower,answer.upper)==(0,0)
    a=identify(dom,b,bs,match(A=1,B=1));assert (a.lower,a.upper)==(F(1,4),F(1,4))
    # A distinct target premise requires distinct exact scope authority.
    q=premise(studies,24)
    with pytest.raises((Held,SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        bind_native(studies,q,**dict(kw,admitted=(q,)))
    qkw,_,_=relation_bundle(q,refs)
    smaller,_=bind_native(studies,q,**qkw)
    b,d,bs=smaller.evidence()
    with pytest.raises(Inconsistent): identify(d,b,bs,match(left=1,right=1))
    # Missing or reordered source identities and cross-scope authority cannot pass.
    with pytest.raises(Held,match='source universe identity'):
        bind_native(studies,p,**dict(kw,source_refs=refs[::-1]))
    no_comp=SourceRelationResolver(relations=relations[:2],authority_registry=AuthorityRegistry(auth))
    with pytest.raises((SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        bind_native(studies,p,**dict(kw,resolver=lambda:no_comp))
    # Revalidation must challenge exact scope and local retained source meaning.
    kw['effective_scope']['fixture']='changed'
    with pytest.raises((SourceRelationAuthorizationError,SourceRelationIntegrityError)):
        target.evidence()
    kw['effective_scope']['fixture']='D17_GENERATED_ONLY'
    assert target.evidence()[0]==p.basis
    saved=left.meanings['Y']
    left.meanings['Y']=replace(saved,edition='changed')
    with pytest.raises(Held,match='changed source evidence or interpretation'):
        target.evidence()
    left.meanings['Y']=saved
    assert target.evidence()[0]==p.basis
    issuer=right.acquired[0]._resolver
    issuer.record=replace(issuer.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):
        target.evidence()
    print('D17 actual separate source frames',len(bs),'generated target 32 overlap=0; target 24 inconsistent',flush=True)
