"""Synthetic receipt-shaped fixtures: no scientific review or native authorization."""
import copy
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed,received_fixture,compile_received,received_guard


def fixture():
    doc,row=typed();a=received_fixture(doc,row,{'effective_alternatives':{'1':{'literal_native_label':'Yes'}},'special_states':{}})
    p={'predecessor_archive_sha256':'1'*64,'predecessor_extraction_sha256':'2'*64,'predecessor_receipt':'TEST_ONLY_PRIOR_RECEIPT','member_basis':'EXACT_HISTORICAL_EFFECTIVE_OD_DEPENDENCY_LISTS_NOT_COHADMINISTRATION'}
    f='q101';group={'maximum_selected':1,'members':[f],'source_scope':'SYNTHETIC REFERENCE ONLY'}
    for v in doc['response_slots'][0]['values']:
        for o in v['occurrences']:
            o['multiplicity_order_rank_fields'].update(kind='MULTISELECT_CHILD_COLUMN',source_native_selection_group_maximum=1,source_native_selection_group_member_count=1,source_native_selection_group_member_index=0)
    def aux(st,key,body,members):
        old=copy.deepcopy(a['objects'][a['fields'][members[0]]['field_records'][st]])
        rid='FIXTURE:'+st+':legacy_aux:'+key+':'+m.canonical_sha256(body)
        binding={k:copy.deepcopy(a['objects'][a['fields'][k]['field_records'][st]]['bindings'][k]) for k in members}
        old.update(id=rid,key='legacy_aux:'+key,body=body,object_sha256=m.canonical_sha256(body),bindings=binding,provenance={**p,'predecessor_id':'PRIOR:'+key+':TEST','predecessor_body_sha256':m.canonical_sha256(body),'predecessor_bindings':binding})
        a['objects'][rid]=old;a['receipt']['body']['active_records'][st+':'+old['key']]=rid
        for k in members:
            ob=a['objects'][a['fields'][k]['field_records'][st]];b=ob['body']
            if 'legacy_body' not in b:
                b['legacy_body']={'test':'archived predecessor','field':k};b['legacy_body_sha256']=m.canonical_sha256(b['legacy_body']);b['auxiliary_rule_refs']=[]
                ob['provenance']={**p,'predecessor_body_sha256':b['legacy_body_sha256']}
            b['auxiliary_rule_refs'].append(old['key']);ob['object_sha256']=m.canonical_sha256(b);a['fields'][k]['object_ids'].append(rid)
        a['receipt']['object_sha256']=m.canonical_sha256(a['receipt']['body']);return rid
    hdr=aux('O','O_LEDGER:header',{'scope':'TEST ONLY'},list(a['fields']));gid=aux('D','D_LEDGER:groups:TEST',group,[f]);return doc,a,hdr,gid

def test_continuing_legacy_aux_full_compilation():
    doc,a,hdr,gid=fixture();old=copy.deepcopy(doc);d=compile_received(doc,a);p=d['evidence']['received_od'];assert doc==old
    assert p['groups'][gid]['body']==a['objects'][gid]['body'];assert p['fields']['q101']['group_ids']==[gid];assert p['fields']['country']['group_ids']==[]
    assert all(hdr in x['objects'] for x in p['fields'].values());m.verify_received_od_projection(d);assert received_guard(d,doc,a)['group_refs']==1

@pytest.mark.parametrize('mut,err',[
    ('header_member','HEADER_CENSUS'),('group_member','GROUP_CENSUS'),('group_body','PREDECESSOR'),('parent_topology','SELECTION_TOPOLOGY'),('missing_ref','REFERENCE_ANTI_JOIN'),('foreign_ref','MEMBER_REF'),('duplicate_ref','REF_SHAPE'),('field_preimage','FIELD_PREDECESSOR'),('lineage','LINEAGE'),('missing_dep','DEPENDENCY_ANTI_JOIN'),('absent_parent_slot','GROUP_RESPONSE_SLOT_MISSING')])
def test_auxiliary_rehashed_refusals(mut,err):
    doc,a,hdr,gid=fixture();obj=a['objects'][gid];f=a['objects'][a['fields']['q101']['field_records']['D']];b=f['body']
    if mut=='header_member':a['objects'][hdr]['bindings'].pop('country')
    elif mut=='group_member':obj['body']['members']=['country'];obj['object_sha256']=m.canonical_sha256(obj['body']);obj['provenance']['predecessor_body_sha256']=obj['object_sha256']
    elif mut=='group_body':obj['body']['source_scope']='altered';obj['object_sha256']=m.canonical_sha256(obj['body'])
    elif mut=='parent_topology':doc['response_slots'][0]['values'][0]['occurrences'][0]['multiplicity_order_rank_fields']['source_native_selection_group_maximum']=2
    elif mut=='missing_ref':b['auxiliary_rule_refs']=[]
    elif mut=='foreign_ref':b['auxiliary_rule_refs']=['legacy_aux:D_LEDGER:groups:FOREIGN']
    elif mut=='duplicate_ref':b['auxiliary_rule_refs']*=2
    elif mut=='field_preimage':b['legacy_body']['test']='changed'
    elif mut=='lineage':f['provenance']['predecessor_receipt']='FOREIGN'
    elif mut=='missing_dep':a['fields']['q101']['object_ids'].remove(gid)
    elif mut=='absent_parent_slot':doc['response_slots']=[]
    f['object_sha256']=m.canonical_sha256(b)
    with pytest.raises(m.SourceMappingMetadataError,match=err):compile_received(doc,a)

@pytest.mark.parametrize('mode',['compile','guard'])
def test_preview_marker_refuses_even_with_receipt(mode):
    doc,a,_,_=fixture();d=compile_received(doc,a);a['unreceived_pool_sha256']='9'*64
    with pytest.raises(m.SourceMappingMetadataError,match='UNRECEIVED_POOL_SCOPE'):
        compile_received(doc,a) if mode=='compile' else received_guard(d,doc,a)

def test_rehashed_compiled_group_incidence_refuses():
    doc,a,_,gid=fixture();d=compile_received(doc,a);p=d['evidence']['received_od'];p['fields']['q101']['group_ids']=[]
    next(x for x in d['evidence']['pinned_inputs'] if x['kind']=='RECEIVED_OD_COMPILED_PLAN')['sha256']=m.canonical_sha256(p)
    with pytest.raises(m.SourceMappingMetadataError,match='CONTINUING_GROUP_INCIDENCE'):m.verify_received_od_projection(d)
