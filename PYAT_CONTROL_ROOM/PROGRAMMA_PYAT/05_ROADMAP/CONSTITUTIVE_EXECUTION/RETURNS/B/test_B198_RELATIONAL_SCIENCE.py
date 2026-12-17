"""Actual U01/B155/U07 relational source and provenance integration."""
from dataclasses import replace
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import RelationSchema,RelationalFact,RelationalRule
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold
from B198_RELATIONAL_SCIENCE import Mapping,Probe,Limits,GraphInquiry,assess


def fixture():
    worker=Entity('person','a');plant=Entity('institution','b');owner=Entity('person','c')
    schemas=(RelationSchema('works',('worker','plant'),(('worker','person'),('plant','institution'))),
             RelationSchema('controls',('owner','plant'),(('owner','person'),('plant','institution'))),
             RelationSchema('dependence',('worker','owner'),(('worker','person'),('owner','person'))))
    def fact(n,**kw):return RelationalFact(n,tuple(kw.items()))
    facts=(fact('works',worker=worker,plant=plant),fact('controls',owner=owner,plant=plant),fact('dependence',worker=worker,owner=owner))
    rule=RelationalRule('qualified joint relation','works','controls',(('plant','plant'),),'dependence',(('worker','left','worker'),('owner','right','owner')))
    sources=tuple(Source('generated register','1','archive://'+str(i),'pin','generated custodian') for i in range(3))
    lenses=tuple(Lens(s,Entity('record','r'+str(i)),'relation',(),'1900','','DOCUMENTED','qualified register reading') for i,s in enumerate(sources))
    operands=tuple(Operand('o'+str(i),'independent register',(l,),False,'qualified relation reading') for i,l in enumerate(lenses))
    q=Inquiry('Do material relations compose?',operands,'qualified question')
    maps=tuple(Mapping(a.name,canonical(True),f,'qualified exact relation correspondence') for a,f in zip(operands,facts))
    probes=tuple(Probe('p'+str(i),f,'qualified proposition','qualified inquiry probe') for i,f in enumerate(facts))
    g=GraphInquiry(q,'1900',(),schemas,(rule,),maps,probes,Limits(),'same qualified historical context')
    def bundle(i,status='ASSERTED',v=True,tag='first'):
        l=lenses[i];return Bundle('generated record',l.source,(observe(l.predicate,l.subject,v,l.source,tag,at=l.at,mode=l.mode,status=status),))
    rows=(bundle(0),bundle(1));fabric=EvidenceFabric.empty()
    for b in rows:fabric=fabric.admit(b)
    ad=(*sources,*lenses,*operands,q,*schemas,rule,*maps,*probes,g,*rows)
    return g,fabric,ad,bundle,rows


def test_actual_composition_proof_and_explicit_denials():
    q,f,ad,bundle,rows=fixture();r=assess(q,f,admitted=ad)
    assert dict(r['concepts'])=={'p0':'SUPPORTED_ONLY','p1':'SUPPORTED_ONLY','p2':'SUPPORTED_ONLY'}
    p=r['probes'][2];assert set(p[3])=={q.mappings[0].fact.id,q.mappings[1].fact.id} and not p[4]
    assert len(r['closure']['derivations'])==1 and len(f.history)==2
    denial=bundle(2,'DENIED');g=f.admit(denial);r=assess(q,g,admitted=(*ad,denial))
    assert dict(r['concepts'])['p2']=='CONFLICTED' and r['probes'][2][4]==(q.probes[2].fact.id,)
    den=bundle(0,'DENIED',tag='contrary');g=g.admit(den);r=assess(q,g,admitted=(*ad,denial,den))
    assert dict(r['concepts'])['p0']=='CONFLICTED' and q.probes[0].fact.id in r['probes'][2][4]
    h=g.revoke(rows[0].id);r=assess(q,h,admitted=(*ad,denial,den))
    assert dict(r['concepts'])=={'p0':'COUNTERSUPPORTED_ONLY','p1':'SUPPORTED_ONLY','p2':'COUNTERSUPPORTED_ONLY'}


def test_absence_unknown_and_other_values_do_not_become_denials():
    q,f,ad,bundle,rows=fixture();g=f.revoke(rows[1].id)
    for b in (bundle(1,'UNKNOWN'),bundle(1,'MISSING'),bundle(1,'ASSERTED',False)):
        h=g.admit(b);r=assess(q,h,admitted=(*ad,b))
        assert dict(r['concepts'])=={'p0':'SUPPORTED_ONLY','p1':'UNRESOLVED','p2':'UNRESOLVED'}
    assert not assess(q,g,admitted=ad)['closure']['derivations']


def test_exact_qualification_and_closure_budget():
    q,f,ad,bundle,rows=fixture()
    for x in (q,q.rules[0],q.schemas[0],q.mappings[0],q.probes[0],rows[0]):
        with pytest.raises(ScienceHold):assess(q,f,admitted=tuple(y for y in ad if y!=x))
    wrong=replace(q,at='1901')
    with pytest.raises(ScienceHold,match='cross-cut'):assess(wrong,f,admitted=(*ad,wrong))
    tight=replace(q,limits=Limits(facts=1))
    with pytest.raises(ScienceHold,match='envelope'):assess(tight,f,admitted=(*ad,tight))
    tight=replace(q,limits=Limits(rounds=1))
    with pytest.raises(ScienceHold,match='closure'):assess(tight,f,admitted=(*ad,tight))


def test_contradicted_intermediate_is_not_exclusive_but_alternate_clean_proof_can_be():
    q,f,ad,bundle,rows=fixture();den=bundle(0,'DENIED',tag='contradicted premise');g=f.admit(den)
    r=assess(q,g,admitted=(*ad,den))
    assert dict(r['logical_concepts'])['p2']=='SUPPORTED_ONLY' and dict(r['concepts'])['p2']=='UNRESOLVED'
    assert r['probes'][2][4]==(q.probes[0].fact.id,) and not r['probes'][2][5]
    # A separately mapped direct assertion supplies a nonconflicted alternative.
    b=bundle(2);h=g.admit(b);r=assess(q,h,admitted=(*ad,den,b))
    assert dict(r['concepts'])['p2']=='SUPPORTED_ONLY' and r['probes'][2][5]==(q.probes[2].fact.id,)
