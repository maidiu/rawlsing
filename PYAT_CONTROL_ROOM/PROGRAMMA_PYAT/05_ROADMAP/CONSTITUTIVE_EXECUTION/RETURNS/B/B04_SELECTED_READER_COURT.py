"""Independent generated-source R5 country -> S2F -> selected S04/I05 consumer court.
No original source or authority. Run at the exact R5 candidate source cut.
"""
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import pytest
from rawlsing_next.pre553_physical_decoder import PHYSICAL_METADATA_CONTRACT
from rawlsing_next.pre553_country_numeric_carrier import build_country
from rawlsing_next.pre553_carrier_execution import RuntimeObjectCatalog
from rawlsing_next.pre553_empirical_objects import semantic_hash, ExactRef
from rawlsing_next.pre553_issued_workload import NativeWorkload, IssuedWorkloadRecord, canonical, operation_jobs
from rawlsing_next.pre553_route_b_production import I03ExecutionRequest
from rawlsing_next.pre553_saved_durable_delivery import (execute_publish_country, open_country_product, read_country_s04_selected, read_country_i05_roles_selected, SavedDeliveryError)
from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture
from rawlsing_next.tests.test_pre553_empirical_query import (_ref,_query_authority,_branch_predicate,_query,_predicate,_response_leaf)
from rawlsing_next.tests.test_pre553_discovery_exact import (_atom,_d_auth,_discovery_authority,_grammar,_qt,_rule)

class GeneratedOnlyResolver:
    """External fixture input, not a real authority issuer. Never original scope."""
    def __init__(self,record):
        assert record.scope == 'TEST_ONLY_SOURCEFREE'
        self.record=record
    def resolve_current(self,ref):
        if ref != self.record.decision_ref or self.record.scope != 'TEST_ONLY_SOURCEFREE':
            raise ValueError('outside generated fixture')
        return self.record

@pytest.fixture
def product(tmp_path):
    tag='B04-RETAINED-TEST-ONLY'
    fx=_fixture(tag)
    inc=replace(fx['incidence'],file_metadata={
        'contract_schema':PHYSICAL_METADATA_CONTRACT, 'raw_layout_declarations':{},
        'normalized_geometry':{},'display_metadata':{},'decoder_identity':{'fixture':tag}})
    chosen=(1,3); original=fx['projection']
    respondents=tuple(original.respondents[i-1] for i in chosen)
    ids={x.ref.object_id for x in respondents}
    projection=replace(original,respondents=respondents,
        row_bindings=tuple(x for x in original.row_bindings if x.row_ordinal in chosen),
        routing=tuple(x for x in original.routing if x.scoped_respondent_ref['object_id'] in ids))
    qa=_query_authority(tag); da=_d_auth(tag+'-discovery')
    base=_branch_predicate(fx,qa,members=respondents,tag=tag+'-all')
    atom=_predicate(fx,qa,_response_leaf(fx,qa,'X','1'),tag=tag+'-x')
    joint=_query(fx,qa,base,('X','Y'),tag=tag+'-joint')
    unary=_query(fx,qa,base,('Y',),tag=tag+'-y')
    grammar=_grammar(operation='I03-OP-'+tag+'-discovery',
        atoms=[_atom('ALL',base,'BRANCH'),_atom('X1',atom,'RESPONSE')],
        templates=[_qt('Y',unary)],rules=[_rule('pair','PAIR_RESPONSE_COTRAVEL','SINGLE_ATOM',atom_ids=('X1',),baseline_atom_id='ALL',query_template_id='Y',validation={'kind':'DISTRIBUTION_DIFFERS_FROM_BASELINE'})])
    discovery=_discovery_authority(fx,grammar,da)
    cat=RuntimeObjectCatalog((*fx['authorities'],qa,da),(base,atom),(joint,unary),(discovery,))
    req=tuple(I03ExecutionRequest(q.ref,base.ref) for q in (joint,unary)); ds=(discovery.ref,)
    jobs=operation_jobs(req,ds); root=semantic_hash({'fixture':tag}); frontier=semantic_hash({'jobs':jobs,'root':root})
    decision=_ref('TEST_ONLY_DECISION',tag); host='B04-test'; purpose='TEST_ONLY_COUNTRY_DURABLE'
    desc=dict(source_edition=inc.source_sha256,native_item_ids=['X','Y'],release_tag=projection.instrument_release_id,
        routing_and_risk={'fixture':True},carrier={'kind':'COUNTRY_NUMERIC'},country_and_population={'fixture':'A'},
        weight_design_estimand={'measure':'RAW'},missing_and_occurrence_policy={'fixture':True},target_conditioner_roles={'joint':['X','Y']})
    w=NativeWorkload(decision_ref=decision,source_factory_ref=_ref('TEST_ONLY_FACTORY',tag),descriptor=canonical(desc),projection=projection,catalog=cat,requests=req,discoveries=ds,original_u_root=root,expected_frontier_root=frontier)
    record=IssuedWorkloadRecord(decision_ref=decision,source_permission_ref=_ref('TEST_ONLY_SOURCE_PERMISSION',tag),scientific_permission_refs=(_ref('TEST_ONLY_SCIENCE_PERMISSION',tag),),host=host,purpose=purpose,source_sha256=inc.source_sha256,envelope_sha256=semantic_hash(w.envelope()),original_u_root=root,expected_frontier_root=frontier,expected_jobs=jobs,currentness='CURRENT_GRANTED',scope='TEST_ONLY_SOURCEFREE',native_universe_refs=(fx['universe'].ref,))
    resolver=GeneratedOnlyResolver(record)
    path=tmp_path/'country.sqlite'; products=tmp_path/'products';products.mkdir()
    receipt=build_country(inc,country_variable='G',country_value='A',output=path,require_current=lambda:None)
    pub=execute_publish_country(w,resolver,host=host,purpose=purpose,country_path=path,country_receipt=receipt,root_dir=products)
    assert pub.complete and pub.batch_census['unit_count']==3
    path.unlink() # cold readers must not reopen the country body
    opts=dict(expected_root=pub.receipt.root_identity,expected_release_ref=pub.release_identity.release_ref,country_receipt=receipt,workload=w,resolver=resolver,host=host,purpose=purpose)
    return pub.receipt.root_path,opts,joint,unary,discovery,record

def test_actual_selected_read_after_country_deletion(product):
    path,opts,joint,unary,_,_=product
    cold=open_country_product(path,**opts)
    selected=read_country_s04_selected(path,**opts,requests=((joint.ref,0),(unary.ref,None),(joint.ref,None)))
    assert len(selected.reads)==3 and len(selected.selected_unit_hashes)==2
    for read,(ref,index) in zip(selected.reads,((joint.ref,0),(unary.ref,None),(joint.ref,None))):
        old=cold.read_s04(ref,conditioner_index=index)
        assert read.first_consumer.knowledge.ref==old.first_consumer.knowledge.ref
        assert read.observation_scope.ref==old.observation_scope.ref
        assert read.first_consumer.receipt.ref==old.first_consumer.receipt.ref
    assert selected.reads[0].first_consumer.ff01 is not None
    assert selected.reads[0].first_consumer.ff01.semantic_projection()['raw_fully_resolved_joint_n']==1
    assert selected.verification_scope=='SELECTED_I03_S04_ONLY__NOT_FULL_ARCHIVE_AUDIT'
    one=read_country_s04_selected(path,**opts,requests=((joint.ref,None),))
    duplicate=read_country_s04_selected(path,**opts,requests=((joint.ref,None),(joint.ref,None)))
    assert one.blobs_read==duplicate.blobs_read
    print('selected unique blob reads',one.blobs_read,selected.blobs_read,'duplicate',duplicate.blobs_read)

def test_wrong_pin_or_nonmember_ref_and_revocation(product):
    path,opts,joint,unary,_,record=product
    for change in ({'expected_root':'0'*64},{'host':'other'},{'expected_release_ref':_ref('C11_RELEASE','foreign')}):
        with pytest.raises(ValueError):
            read_country_s04_selected(path,**{**opts,**change},requests=((joint.ref,None),))
    with pytest.raises(ValueError):
        read_country_s04_selected(path,**opts,requests=((_ref('EmpiricalQuerySpec','unvisited'),None),))
    from rawlsing_next import pre553_saved_durable_delivery as delivery
    original=delivery._read_s04
    def revoke(*a,**kw):
        answer=original(*a,**kw)
        opts['resolver'].record=replace(record,currentness='REVOKED')
        return answer
    with patch.object(delivery,'_read_s04',side_effect=revoke) as calls:
        with pytest.raises(ValueError):
            read_country_s04_selected(path,**opts,requests=((joint.ref,None),(unary.ref,None)))
        assert calls.call_count==1
    with pytest.raises(ValueError):read_country_s04_selected(path,**opts,requests=((joint.ref,None),))

def test_actual_selected_i05_frontier_and_role_reception(product):
    path,opts,joint,unary,discovery,_=product
    cold=open_country_product(path,**opts)
    d,=cold._closure.discovery_results
    receipt,=d.receipts
    roles=tuple(x['role'] for x in receipt.candidate_identity['query_roles'])
    assert roles
    selected=read_country_i05_roles_selected(path,**opts,discovery_authority_ref=discovery.ref,
        requests=tuple((receipt.ref,role) for role in roles))
    assert selected.discovery_replay_ref==d.replay_ref
    assert selected.verification_scope=='SELECTED_I05_FRONTIER_AND_ROLES__NOT_FULL_ARCHIVE_AUDIT'
    for (k,role),name in zip(selected.reads,roles):
        old_k,old_role=cold.read_i05_role(receipt.ref,name)
        assert (k.ref,role.ref)==(old_k.ref,old_role.ref)
        assert role.material()['query_role']==name
    with pytest.raises(ValueError):read_country_i05_roles_selected(path,**opts,discovery_authority_ref=discovery.ref,requests=((receipt.ref,'unvisited-role'),))
    with pytest.raises(ValueError):read_country_i05_roles_selected(path,**opts,discovery_authority_ref=discovery.ref,requests=((_ref('DISCOVERY_RECEIPT','unvisited'),roles[0]),))
    print('selected I05 roles',roles,'blobs',selected.blobs_read)

def test_selected_corruption_boundary_and_full_audit(product):
    from rawlsing_next.pre553_durable_empirical_closure import _SelectedI03Archive, BLOB_SUFFIX
    from rawlsing_next.pre553_empirical_objects import exact_ref
    path,opts,joint,unary,_,_=product
    archive=_SelectedI03Archive(path,expected_root=opts['expected_root'])
    def fact_blob(q):
        ref=exact_ref(archive.direct[q.ref.key]['fact_refs'][0]);return archive.blob_dir/(archive.objects[ref.key]['document_hash']+BLOB_SUFFIX)
    first,other=fact_blob(joint),fact_blob(unary)
    assert first!=other
    saved=other.read_bytes();other.write_bytes(b'corrupt unrelated unit')
    try:
        assert len(read_country_s04_selected(path,**opts,requests=((joint.ref,None),)).reads)==1
        with pytest.raises(ValueError):read_country_s04_selected(path,**opts,requests=((unary.ref,None),))
        with pytest.raises(ValueError):open_country_product(path,**opts)
    finally:other.write_bytes(saved)
    saved=first.read_bytes();first.write_bytes(b'corrupt selected unit')
    try:
        with pytest.raises(ValueError):read_country_s04_selected(path,**opts,requests=((joint.ref,None),))
    finally:first.write_bytes(saved)
    assert len(read_country_s04_selected(path,**opts,requests=((joint.ref,None),)).reads)==1

def test_existing_full_cold_workspace_cannot_serve_after_revocation(product):
    from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
    path,opts,joint,_,_,record=product
    cold=open_country_product(path,**opts);w=cold.joint_workspace(joint.ref)
    q=S04Projection((1,),{0:'1'})
    first=w.query(q).material();assert first['raw_selected_full_case_n']==1
    assert first['source_current_check']=='BOUND_GUARD_PRE_POST__NOT_SOURCE_ISSUANCE'
    opts['resolver'].record=replace(record,currentness='REVOKED')
    with pytest.raises(ValueError):w.query(q)
