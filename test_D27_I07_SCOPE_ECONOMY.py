"""D27 actual I01/I07 sourcefree generated workload, not original-data authority."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from types import MappingProxyType
import hashlib, json, statistics, time, sys
import pytest
from rawlsing_next import pre553_empirical_objects as o
from rawlsing_next import pre553_empirical_authority as a
from rawlsing_next import pre553_source_relations as r


def ref(i):
    return o.ExactRef('EmpiricalUniverse@1.0.0', f'generated-universe-{i}', hashlib.sha256(str(i).encode()).hexdigest())


def scope(i):
    return {'instrument': f'generated-{i}', 'waves': [2010, 2015, 2020],
            'questions': [{'id': f'Q{j}', 'eligible': ['ASKED', 'APPLICABLE'],
                           'code': [0, 1, 2, 3]} for j in range(12)],
            'window': {'from': 2010, 'to': 2020}}


def fixture(width=35, n=2, decision='ALLOW'):
    sources=tuple(ref(i) for i in range(width)); use='GENERATED_EXACT_USE'; op='GENERATED_EQUIVALENCE'; sc=scope(3)
    snapshot=o.AuthoritySnapshot(typed_state=decision, producer_replay_locator_or_reference_root='generated-fixture',
      authority_id='generated-issuer', authority_version='1', authority_content_hash='a'*64,
      authority_kind='SOURCE_EQUIVALENCE', decision_state=decision, governed_operations=[op],
      governed_object_families=['SourceUniverseRelation'],
      scope_envelope={'source_universe_refs':[v.as_dict() for v in sources],
                      'target_use_refs':[use,'SECOND_GENERATED_USE'],
                      'predicate_or_risk_set_refs':[scope(i) for i in range(width)]},
      effective_time_or_interval={'from':2010,'to':2020}, parent_authority_refs=[],negative_limit_refs=[],
      supersession_refs=[],interpretation_semantics_fingerprint='generated-fingerprint',replay_protocol_ref='generated-replay')
    kw=dict(relation_kind='SOURCE_SEMANTIC_EQUIVALENCE',source_universe_refs=sources[:n],
       operation_scope=sc,target_use=use,effective_scope={'years':[2010,2020]},directionality_or_symmetric='SYMMETRIC')
    mk=dict(**kw,authority_snapshot=snapshot,authority_operation=op,
      operation_authority_material={'left_semantic_ref':'generated-left','right_semantic_ref':'generated-right',
        'equivalence_scope':sc,'transformation_authority_refs':['generated-exact-transform']},
      producer_replay_locator_or_reference_root='generated-relation')
    relation=r.make_source_universe_relation(**mk)
    resolver=r.SourceRelationResolver(relations=(relation,),authority_registry=a.AuthorityRegistry((snapshot,)))
    q=dict(**kw,relation_ref=relation.ref,expected_authority_operation=op)
    return snapshot,relation,resolver,q,mk


def test_actual_resolver_identity_and_refusals():
    snap,rel,rr,q,mk=fixture(35,8)
    out=rr.require(**q)
    assert out.authorized and out.relation_ref==rel.ref
    assert rr.require(**q)==out
    assert o.semantic_hash(rel.semantic_projection())==rel.content_hash
    assert o.semantic_hash(snap.semantic_projection())==snap.content_hash
    for change in [{'target_use':'WRONG'}, {'operation_scope':scope(34)},
                   {'expected_authority_operation':'WRONG'}, {'source_universe_refs':(ref(0),ref(34))}]:
        with pytest.raises(r.SourceRelationAuthorizationError): rr.require(**(q|change))
    with pytest.raises(r.SourceRelationIntegrityError):
        r.SourceRelationResolver(relations=(rel,),authority_registry=a.AuthorityRegistry(()))
    # Revoke via current exact registry (no permission memo survives resolution).
    rr._registry=a.AuthorityRegistry(())
    with pytest.raises((r.SourceRelationAuthorizationError,a.Pre553AuthorityError)):
        rr.require(**q)


def test_material_integrity():
    snap,rel,rr,q,mk=fixture(35,2)
    data=rel.as_dict(); assert o.semantic_hash(rel.semantic_projection())==rel.content_hash
    data['semantic_fields']['operation_scope']['questions'][0]['code'].append(99)
    assert o.semantic_hash(rel.semantic_projection())==rel.content_hash
    assert o.semantic_hash(rel.semantic_projection())!=o.semantic_hash({k:v for k,v in data.items() if k not in ('object_id','content_hash')})
    with pytest.raises(TypeError): rel.operation_scope['instrument']='changed'
    for bad in [float('nan'),float('inf'),1.25,{2:'nonstring key'},b'bytes',{'x':[0,float('nan')]}]:
        with pytest.raises(o.Pre553IntegrityError): o.canonical_json(bad)
    v={'é':[Decimal('1.250'),Fraction(2,3),False,None], 'a':{'z':1,'b':2}, 'ref':ref(1)}
    c=o.canonical_json(v); assert c==o.canonical_json(o._freeze_semantic_descendants(o.canonicalize(v)))
    assert list(o.canonicalize(v))==['a','ref','é']


def benchmark():
    results=[]
    for width,n,calls in [(35,2,100),(35,8,100),(35,32,20),(128,2,40)]:
        snap,rel,rr,q,mk=fixture(width,n)
        output=rr.require(**q)
        times=[]
        for _ in range(3):
            t=time.perf_counter();
            for i in range(calls): assert rr.require(**q)==output
            times.append(time.perf_counter()-t)
        results.append({'scope_width':width,'relation_sources':n,'calls':calls,'seconds':times,'median':statistics.median(times),'decision_replay':output.replay_identity,'relation_hash':rel.content_hash,'authority_hash':snap.content_hash})
    print(json.dumps(results,indent=2))

if __name__=='__main__': benchmark()


def snapshot_with(snapshot, **changes):
    material=snapshot.semantic_projection()
    fields=material.pop('semantic_fields')
    if 'decision_state' in changes: material['typed_state']=changes['decision_state']
    return o.AuthoritySnapshot(**material, **(fields|changes))


@pytest.mark.parametrize('count',[1,2,8,32])
def test_batch_matches_single_owner(count):
    snap,*_=fixture(35,2)
    kw=dict(authority_kind='SOURCE_EQUIVALENCE',operation='GENERATED_EQUIVALENCE',
            object_family='SourceUniverseRelation',target_use_ref='GENERATED_EXACT_USE',
            predicate_or_risk_set_ref=scope(3))
    refs=tuple(ref(i).as_dict() for i in range(count))
    # Do not hide a failure in a later source or later kind/scope field.
    cases=[(snap,refs,kw), (snap,refs+(ref(99).as_dict(),),kw),
           (snap,(ref(99).as_dict(),)+refs,kw),
           (snap,refs+(ref(99).as_dict(),),kw|{'target_use_ref':'absent'}),
           (snap,refs,kw|{'predicate_or_risk_set_ref':scope(99)}),
           (snap,refs,kw|{'authority_kind':'SOURCE_BACKFILL'}),
           (snap,refs,kw|{'operation':'WRONG'}),
           (snap,refs,kw|{'object_family':'EmpiricalFact'}),
           (snapshot_with(snap,decision_state='DENY'),refs,kw),
           (snap,refs+(False,),kw)]
    for ss,rs,opts in cases:
        def old():
            for item in rs: a.require_positive_authority(ss,source_universe_ref=item,**opts)
            return ss
        def new(): return a.require_positive_authority_for_sources(ss,source_universe_refs=rs,**opts)
        try: expected=old()
        except a.Pre553AuthorityError as e:
            with pytest.raises(type(e),match='.*') as err: new()
            assert str(err.value)==str(e)
        else: assert new() is expected


def test_scope_shapes_and_no_cross_request_index():
    snap,rel,rr,q,mk=fixture(35,8)
    args=dict(authority_kind='SOURCE_EQUIVALENCE',operation='GENERATED_EQUIVALENCE',
       object_family='SourceUniverseRelation',target_use_ref='GENERATED_EXACT_USE',predicate_or_risk_set_ref=scope(3))
    refs=(ref(0).as_dict(),ref(1).as_dict())
    for allowed in ['EXPLICIT_UNRESTRICTED',ref(0).as_dict(),[ref(0).as_dict(),ref(1).as_dict()],None]:
        sc=snap.semantic_projection()['semantic_fields']['scope_envelope']; sc['source_universe_refs']=allowed
        ss=snapshot_with(snap,scope_envelope=sc)
        try:
            for item in refs: a.require_positive_authority(ss,source_universe_ref=item,**args)
        except a.Pre553AuthorityError as e:
            with pytest.raises(type(e)) as err: a.require_positive_authority_for_sources(ss,source_universe_refs=refs,**args)
            assert str(err.value)==str(e)
        else: assert a.require_positive_authority_for_sources(ss,source_universe_refs=refs,**args) is ss
    for empty in [(),(None,)]:
        with pytest.raises(a.Pre553AuthorityError,match='nonempty exact source set'): a.require_positive_authority_for_sources(snap,source_universe_refs=empty,**args)
    assert rr.require(**q).authorized
    rr._registry=a.AuthorityRegistry((snapshot_with(snap,decision_state='DENY'),))
    with pytest.raises(r.SourceRelationAuthorizationError): rr.require(**q)
    rr._registry=a.AuthorityRegistry((snap,))
    assert rr.require(**q).authorized


def test_scope_material_work_eliminated(monkeypatch):
    snap,rel,rr,q,mk=fixture(35,8)
    key=a._material_key; calls=[]
    def count(value):
        if isinstance(value, (dict, MappingProxyType)) and 'questions' in value: calls.append(value)
        return key(value)
    monkeypatch.setattr(a,'_material_key',count)
    assert rr.require(**q).authorized
    # 35 authorized predicate scopes and the needle, once rather than 8 times.
    assert len(calls)==36
    calls.clear(); assert rr.require(**q).authorized
    assert len(calls)==36  # revalidate, no persisted positive cache
