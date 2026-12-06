"""Sourcefree compiler + projection court. Fixture envelopes are NOT scientific receipts."""
import copy
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed,received_fixture,compile_received,received_guard
from rawlsing_next.pre553_r157_projection_adapter import SourceConfig,build_governed_c11_projection

def fixture():
    doc,row=typed();a=received_fixture(doc,row,{'effective_alternatives':{'1':{'literal_native_label':'Yes'}},'special_states':{}})
    old=next(iter(a['objects'].values()));body={'scope':'REFERENCE_ONLY_TEST','limits':['No operative use']};rid='FIXTURE:rule:archive:'+m.canonical_sha256(body)
    o=copy.deepcopy(old);o.update(id=rid,key='rule:archive',body=body,object_sha256=m.canonical_sha256(body));a['objects'][rid]=o
    a['receipt']['body']['active_records'][o['stage']+':'+o['key']]=rid
    a['receipt']['object_sha256']=m.canonical_sha256(a['receipt']['body']);a['reference_only_unconsumed_rule_ids']=[rid];return doc,a,rid

def test_reference_only_full_roster_consumes_no_rule():
    doc,a,rid=fixture();d=compile_received(doc,a);p=d['evidence']['received_od'];assert p['reference_only_unconsumed_rule_ids']==[rid] and p['object_hashes'][rid]==a['objects'][rid]['object_sha256'];assert all(rid not in f['objects'] for f in p['fields'].values());m.verify_received_od_projection(d);SourceConfig(d);build_governed_c11_projection(d);assert received_guard(d,doc,a)['shared_objects']==len(a['objects'])

@pytest.mark.parametrize('mutation,err',[
 ('omitted','UNCONSUMED_ACTIVE_OBJECT'),('missing_body','ACTIVE_OBJECT_CENSUS'),('duplicate','REFERENCE_ONLY_RULE_CENSUS'),('referenced','UNCONSUMED_ACTIVE_OBJECT'),('foreign_id','UNCONSUMED_ACTIVE_OBJECT'),('not_rule','REFERENCE_ONLY_RULE_SCOPE'),('empty_binding','REFERENCE_ONLY_RULE_SCOPE'),('body_drift','OBJECT_IDENTITY'),('member_drift','MEMBER_ROW'),('field_body','REFERENCE_ONLY_RULE_SCOPE'),('not_list','REFERENCE_ONLY_RULE_CENSUS')])
def test_archive_rule_refusals(mutation,err):
    doc,a,rid=fixture();ob=a['objects'][rid]
    if mutation=='omitted':a.pop('reference_only_unconsumed_rule_ids')
    elif mutation=='missing_body':a['objects'].pop(rid)
    elif mutation=='duplicate':a['reference_only_unconsumed_rule_ids']=[rid,rid]
    elif mutation=='referenced':a['reference_only_unconsumed_rule_ids']=sorted([rid,a['fields']['q101']['object_ids'][0]])
    elif mutation=='foreign_id':a['reference_only_unconsumed_rule_ids']=['foreign']
    elif mutation=='not_rule':
        a['receipt']['body']['active_records'].pop(ob['stage']+':'+ob['key']);ob['key']='other:archive';a['receipt']['body']['active_records'][ob['stage']+':'+ob['key']]=rid;a['receipt']['object_sha256']=m.canonical_sha256(a['receipt']['body'])
    elif mutation=='empty_binding':ob['bindings']={}
    elif mutation=='body_drift':ob['body']['scope']='drift'
    elif mutation=='member_drift':next(iter(ob['bindings'].values()))['row_sha256']='0'*64
    elif mutation=='field_body':ob['body']['field']='q101';ob['object_sha256']=m.canonical_sha256(ob['body'])
    elif mutation=='not_list':a['reference_only_unconsumed_rule_ids']=rid
    with pytest.raises(m.SourceMappingMetadataError,match=err):compile_received(doc,a)

def test_rehashed_projection_partition_refuses():
    doc,a,rid=fixture();d=compile_received(doc,a);p=d['evidence']['received_od'];p['reference_only_unconsumed_rule_ids']=[]
    next(x for x in d['evidence']['pinned_inputs'] if x['kind']=='RECEIVED_OD_COMPILED_PLAN')['sha256']=m.canonical_sha256(p)
    with pytest.raises(m.SourceMappingMetadataError,match='REFERENCE_ONLY_RULE_PARTITION'):m.verify_received_od_projection(d)
