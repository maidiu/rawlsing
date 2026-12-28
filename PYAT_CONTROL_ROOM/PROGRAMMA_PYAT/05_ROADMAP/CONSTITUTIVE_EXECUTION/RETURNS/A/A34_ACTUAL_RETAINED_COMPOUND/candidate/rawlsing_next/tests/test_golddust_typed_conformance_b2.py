"""Source-free tests of actual compiler, decoder classifier, R157 facade and guard.
No native source file or original respondent row is opened by these tests.
"""
import copy
import hashlib
import json
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.pre553_r157_projection_adapter import SourceConfig, build_governed_c11_projection, project_c11_candidate_from_config
from rawlsing_next.pre553_physical_decoder import classify_physical_value, PhysicalCell
from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key
from rawlsing_next.tests.test_pyat940_s1b_support import make_config
from rawlsing_next.tests.test_pre553_source_mapping_metadata import SOURCE_SHA, CODEBOOK_SHA, _row

EXT = {'kind':'extended','reader_token':'a','stata_token':'.a'}
STRING = {'kind':'discrete','value':'a'}

def typed(fmt='DTA', typ='numeric', declarations=None, labels=None, values=None):
    declarations=copy.deepcopy([EXT] if declarations is None and typ=='numeric' else [STRING] if declarations is None else declarations)
    labels=copy.deepcopy(({'1':'Yes','a':"Don't know"} if typ=='numeric' else {'1':'Yes','01':'Different answer','a':"Don't know"}) if labels is None else labels)
    values=list((1.0,'a',None) if typ=='numeric' else ('1','01','a',None)) if values is None else list(values)
    row=_row(labels={},kind='none')
    row['native_value_labels_json']=json.dumps(labels,ensure_ascii=False)
    row['native_missing_kind']='typed_declarations'
    row['native_missing_declarations_json']=json.dumps({'kind':'typed_declarations','source_format':fmt,'value_type':typ,'declarations':declarations})
    row['native_missing_values_json']=json.dumps([v.get('reader_token',v.get('value')) for v in declarations])
    row['special_state_dispositions_json']=json.dumps({v.get('reader_token',v.get('value')):'NATIVE_USER_MISSING' for v in declarations})
    # Synthetic selected parent; raw states are generated using incumbent
    # decoder classifier, not derived by the code under test.
    doc=make_config(source_format=fmt,active_source_sha256=SOURCE_SHA,row_count=len(values),original=True,keyed=False,values=values)
    physical=doc['physical_slots'][0]
    physical.update(storage_type='double' if typ=='numeric' else 'string', value_labels=labels,missing_declarations=declarations)
    physical['codebook_mapping']['row_hash']=m.canonical_sha256(row)
    for v in doc['response_slots'][0]['values']:
        state,decl=classify_physical_value(v['raw_value'],tuple(declarations))
        v.update(missing_state=state.value,source_missing_declaration=decl,canonical_value=None,transform_authority_ref=None,extra_authority_refs=[])
        v['response_state']='MISSING' if v['raw_value'] is None else 'DK' if decl is not None else 'SUBSTANTIVE_RESPONSE'
    return doc,row

def compile_(doc,row,**kw):
    opts=dict(codebook_sha256=CODEBOOK_SHA,expected_codebook_sha256=CODEBOOK_SHA,expected_parent_canonical_sha256=m.canonical_sha256(doc),expected_source_sha256=SOURCE_SHA,expected_source_id='SRC09')
    opts.update(kw)
    return m.compile_source_mapping_successor(doc,[row],**opts)

def update_row(doc,row):
    doc['physical_slots'][0]['codebook_mapping']['row_hash']=m.canonical_sha256(row)

def byraw(out):
    return {v['raw_value']:v for v in out.document['response_slots'][0]['values']}

@pytest.mark.parametrize('fmt,typ',[('DTA','numeric'),('SAV','string'),('DTA','string')])
def test_typed_full_r157_compilation(fmt,typ):
    ds=[] if fmt=='DTA' and typ=='string' else None
    labels={'1':'Yes','01':'Different answer','a':'literal a'} if fmt=='DTA' and typ=='string' else None
    doc,row=typed(fmt,typ,ds,labels)
    frozen=copy.deepcopy(doc);out=compile_(doc,row);SourceConfig(out.document)
    assert doc==frozen
    assert out.document['physical_slots'][0]['missing_declarations']==frozen['physical_slots'][0]['missing_declarations']
    values=byraw(out)
    if typ=='string':
        assert values['1']['response_state']==values['01']['response_state']=='SUBSTANTIVE_RESPONSE'
        assert physical_value_binding_key('1','OBSERVED_STORAGE_VALUE')!=physical_value_binding_key('01','OBSERVED_STORAGE_VALUE')!=physical_value_binding_key(1.0,'OBSERVED_STORAGE_VALUE')
    a=values['a'];expected='FORMAT_EXTENDED_MISSING' if typ=='numeric' else 'FORMAT_USER_MISSING_VALUE' if fmt=='SAV' else 'OBSERVED_STORAGE_VALUE'
    assert a['missing_state']==expected
    assert a['response_state']==('SUBSTANTIVE_RESPONSE' if expected=='OBSERVED_STORAGE_VALUE' else 'DK')
    assert values[None]['missing_state']=='SYSTEM_MISSING'
    # Actual R157 projection + C11 consumer on synthetic PhysicalCells.
    projection=build_governed_c11_projection(out.document)
    raw_values=[v['raw_value'] for v in frozen['response_slots'][0]['values']]
    cells=[]
    for i,raw in enumerate(raw_values,1):
        state,decl=classify_physical_value(raw,tuple(frozen['physical_slots'][0]['missing_declarations']))
        cells.append(PhysicalCell(i,1,'q101',raw,state,decl))
        cells.append(PhysicalCell(i,2,'country',1.0,classify_physical_value(1.0,())[0],None))
    result=project_c11_candidate_from_config(out.document,projection,cells=cells,source_sha256=SOURCE_SHA,row_count=len(raw_values))
    events=result.respondent_events
    assert len(events)==len(raw_values)
    assert sorted(e.response_state for e in events)==sorted(v['response_state'] for v in values.values())

@pytest.mark.parametrize('mutation,error',[
    ('unknown-parent','TYPED_PHYSICAL_DECLARATION_EVIDENCE_REQUIRED'),
    ('wrong-format','TYPED_SOURCE_FORMAT_CONFLICT'),
    ('wrong-type','TYPED_STORAGE_TYPE_CONFLICT'),
    ('wrong-row-hash','TYPED_PARENT_ROW_HASH_CONFLICT'),
    ('parent-empty','CODEBOOK_PHYSICAL_MISSING_DECLARATION_CONFLICT'),
    ('unbound-token','TYPED_EXTENDED_TOKEN_NOT_IN_SELECTED_INCIDENCE'),
    ('raw-alias','TYPED_NUMERIC_STORAGE_REQUIRED'),
    ('duplicate-numeric-key','CODEBOOK_DUPLICATE_NUMERIC_LABEL'),
    ('duplicate-extended-key','CODEBOOK_DUPLICATE_NUMERIC_LABEL'),
    ('label-text-change','CODEBOOK_PHYSICAL_LABEL_TEXT_CONFLICT'),
    ('vocabulary','TYPED_MISSING_VALUES_CONFLICT'),
    ('token-conflict','TYPED_EXTENDED_TOKEN_CONFLICT'),
    ('duplicate-point','TYPED_DECLARATION_DUPLICATE'),
    ('discrete-dta','TYPED_DTA_DECLARATION_KIND'),
    ('missing-independent-pin','TYPED_INDEPENDENT_INPUT_PINS_REQUIRED'),
    ('wrong-independent-pin','PARENT_CONFIG_CANONICAL_PIN_MISMATCH'),
])
def test_typed_refusal(mutation,error):
    doc,row=typed();p=doc['physical_slots'][0];kwargs={}
    if mutation=='unknown-parent':p['missing_declarations']=None
    elif mutation=='wrong-format':doc['identity']['source_format']='SAV'
    elif mutation=='wrong-type':p['storage_type']='string'
    elif mutation=='wrong-row-hash':p['codebook_mapping']['row_hash']='e'*64
    elif mutation=='parent-empty':p['missing_declarations']=[]
    elif mutation=='unbound-token':doc['response_slots'][0]['values'][1]['raw_value']='b'
    elif mutation=='raw-alias':doc['response_slots'][0]['values'][1]['raw_value']='.a'
    elif mutation=='duplicate-numeric-key':row['native_value_labels_json']=json.dumps({'1':'Yes','1.0':'Alias','a':"Don't know"})
    elif mutation=='duplicate-extended-key':row['native_value_labels_json']=json.dumps({'1':'Yes','a':"Don't know",'.a':'Alias'})
    elif mutation=='label-text-change':row['native_value_labels_json']=json.dumps({'1':'Yes ','a':"Don't know"})
    elif mutation=='vocabulary':row['native_missing_values_json']=json.dumps(list('abcdefghijklmnopqrstuvwxyz'))
    elif mutation=='token-conflict':row['native_missing_declarations_json']=json.dumps({'kind':'typed_declarations','source_format':'DTA','value_type':'numeric','declarations':[dict(EXT,stata_token='.b')]})
    elif mutation=='duplicate-point':row['native_missing_declarations_json']=json.dumps({'kind':'typed_declarations','source_format':'DTA','value_type':'numeric','declarations':[EXT,EXT]})
    elif mutation=='discrete-dta':row['native_missing_declarations_json']=json.dumps({'kind':'typed_declarations','source_format':'DTA','value_type':'numeric','declarations':[{'kind':'discrete','value':99}]})
    elif mutation=='missing-independent-pin':kwargs['expected_codebook_sha256']=None
    elif mutation=='wrong-independent-pin':kwargs['expected_parent_canonical_sha256']='f'*64
    if mutation!='wrong-row-hash':update_row(doc,row)
    frozen=copy.deepcopy(doc)
    with pytest.raises(m.SourceMappingMetadataError,match=error):compile_(doc,row,**kwargs)
    assert doc==frozen

def test_dta_vocab_is_not_declared_incidence():
    doc,row=typed(declarations=[],labels={'1':'Yes','.b':'Potential missing label'},values=[1.0,None])
    out=compile_(doc,row);assert set(byraw(out))=={1.0,None}
    assert out.document['physical_slots'][0]['missing_declarations']==[]
    assert 'b' not in byraw(out)

def test_dta_add_only_selected_token():
    doc,row=typed(values=[1.0,None]);out=compile_(doc,row)
    a=byraw(out)['a'];assert a['missing_state']=='FORMAT_EXTENDED_MISSING' and a['response_state']=='DK'
    assert out.derivation['slots'][0]['declared_values_added']==['a']
    assert a['source_missing_declaration']==EXT

def test_unsupported_opaque_string_held_without_invented_label():
    doc,row=typed('DTA','string',[],{'1':'Yes'},['1','unlabelled',None]);out=compile_(doc,row)
    assert byraw(out)['unlabelled']['response_state']=='INVALID_UNRESOLVED'

def test_declared_missing_substantive_not_promoted():
    doc,row=typed();doc['response_slots'][0]['values'][1]['response_state']='SUBSTANTIVE_RESPONSE'
    with pytest.raises(m.SourceMappingMetadataError,match='SUBSTANTIVE_RESPONSE_CONTRADICTS_DECLARED_MISSING'):compile_(doc,row)

def test_changed_typed_authority_refused_without_erasure():
    doc,row=typed('DTA','string',[],{'1':'Yes'},['1','unlabelled',None]);v=doc['response_slots'][0]['values'][1];v['canonical_value']='old'
    with pytest.raises(m.SourceMappingMetadataError,match='AFFECTED_SEPARATE_AUTHORITY_RECONCILIATION'):compile_(doc,row)
    assert v['canonical_value']=='old'

@pytest.mark.parametrize('storage_type',['int8','int16','int32','float','double'])
def test_dta_numeric_storage_types(storage_type):
    doc,row=typed();doc['physical_slots'][0]['storage_type']=storage_type
    out=compile_(doc,row);SourceConfig(out.document)
    assert out.document['physical_slots'][0]['storage_type']==storage_type
    assert byraw(out)['a']['missing_state']=='FORMAT_EXTENDED_MISSING'

def test_typed_coordinate_role_is_explicitly_held():
    doc,row=typed();row['var_name']='country';p=doc['physical_slots'][1];p['missing_declarations']=[EXT];p['value_labels']=json.loads(row['native_value_labels_json']);p['codebook_mapping']['row_hash']=m.canonical_sha256(row)
    # A typed coordinate cannot silently pass as if its raw-copy policy were
    # proven.  The source configuration itself owns that separate operation.
    with pytest.raises(m.SourceMappingMetadataError,match='TYPED_COORDINATE_OR_WEIGHT_HELD'):compile_(doc,row)

# Synthetic envelopes in the incumbent active_records shape; these exercise
# the downstream compilation/guard, NOT receipt issuance or science receiving.
def received_fixture(doc,row,answer):
    fields={};objects={};active={};ed='e'*64;survey='SYNTHETIC_B_TYPED';art='2'*64
    rows={'q101':copy.deepcopy(row),'country':_row(var_name='country',labels={})}
    def obj(stage,key,body,bindings):
        h=m.canonical_sha256(body);rid=f'FIXTURE:{stage}:{key}:{h}'
        ob={'id':rid,'stage':stage,'key':key,'survey':survey,'source_version_sha':ed,'grade':'AUTHOR_CANDIDATE_SOURCE_STATIC','native_workload':None,'kind':'ODCRISJ_'+stage,'body':body,'object_sha256':h,'bindings':bindings}
        objects[rid]=ob;active[stage+':'+key]=rid;return rid
    for f,r in rows.items():
        sha=m.canonical_sha256(r);p=next(v for v in doc['physical_slots'] if v['name']==f);p['codebook_mapping']['row_hash']=sha
        bindings={f:{'row_sha256':sha,'var_id':survey+'@'+ed+':'+f}}
        ids={};deps=[]
        for stage in ('O','D'):
            rule='rule:fixture:'+f
            rr=obj(stage,rule,{'scope':'SYNTHETIC TEST ONLY','field':f},bindings)
            body={'field':f,'source_row_sha256':sha,'observation_scope':'TEST ONLY','limits':['No native authority'],'rule_ref':rule}
            if stage=='D':
                labs=json.loads(r['native_value_labels_json']);decl=json.loads(r['native_missing_declarations_json']);body.update(native_label_sha256=m.canonical_sha256(labs),native_missing_sha256=m.canonical_sha256(decl),literal_codes=list(labs),answer_space=copy.deepcopy(answer) if f=='q101' else {'effective_alternatives':{},'special_states':{}})
            fid=obj(stage,'field:'+f,body,bindings);ids[stage]=fid;deps.extend((fid,rr))
        fields[f]={'row':r,'field_records':ids,'object_ids':deps,'domain_disposition':'SYNTHETIC_TEST_ONLY','disposition':'SOURCE_STATIC_RECEIVED_INHERITANCE'}
    body={'phase':'OD','active_records':active,'operation_progress':{k:{'state':'ACCEPT_SCOPED'} for k in ('O','D')},'review_artifact_sha256':art,'reviewer':'FIXTURE ONLY','receiving_owner':'FIXTURE ONLY','native_workload':None}
    receipt={'id':'FIXTURE:'+m.canonical_sha256(body),'source_sha':art,'source_version_sha':ed,'survey':survey,'stage':'RECEIPT','grade':'REVIEW_RECEIPT_REFERENCE_NOT_OPERATIONAL_AUTHORITY','native_workload':None,'body':body,'object_sha256':m.canonical_sha256(body)}
    return {'operation':'source-local preparation','native_authority':'NOT_GRANTED','receipt':receipt,'objects':objects,'fields':fields,'survey':survey,'scientific_edition':ed,'documentary_successor':None}

def compile_received(doc,a,**kw):
    b=json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode();r=a['receipt']
    opts={'expected_parent_canonical_sha256':m.canonical_sha256(doc),'expected_source_sha256':SOURCE_SHA,'expected_inheritance_sha256':hashlib.sha256(b).hexdigest(),'expected_receipt_id':r['id'],'expected_receipt_artifact_sha256':r['source_sha'],'expected_documentary_codebook_sha256':a['scientific_edition']};opts.update(kw)
    return m.compile_received_od(doc,b,**opts)['document']

def received_guard(d,doc,a):
    return m.verify_effective_od_local_binding(d,a,expected_extraction_sha256=m.canonical_sha256(a),expected_config_sha256=m.canonical_sha256(d),expected_source_sha256=SOURCE_SHA,parent_document=doc,expected_parent_sha256=m.canonical_sha256(doc))

@pytest.mark.parametrize('fmt,typ',[('DTA','numeric'),('SAV','string'),('DTA','string')])
def test_continuing_typed_received_projection(fmt,typ):
    ds=[] if fmt=='DTA' and typ=='string' else None
    labels={'1':'Yes','01':'Different answer','a':'literal a'} if fmt=='DTA' and typ=='string' else None
    doc,row=typed(fmt,typ,ds,labels);doc['physical_slots'][1]['missing_declarations']=[]
    answer={'effective_alternatives':{'1':{'literal_native_label':'Yes'}},'special_states':{}}
    if typ=='string':answer['effective_alternatives']['01']={'literal_native_label':'Different answer'}
    if ds==[]:answer['effective_alternatives']['a']={'literal_native_label':'literal a'}
    else:answer['special_states']['a' if typ=='string' else '.a']={'native':True,'native_declared_missing':True,'effective_label':"Don't know"}
    a=received_fixture(doc,row,answer);frozen=copy.deepcopy(doc);d=compile_received(doc,a)
    assert doc==frozen
    m.verify_received_od_projection(d);SourceConfig(d);assert received_guard(d,doc,a)['fields']==2
    values={v['raw_value']:v for v in d['response_slots'][0]['values']}
    assert values['a']['response_state']==('SUBSTANTIVE_RESPONSE' if ds==[] else 'DK')
    plan=d['evidence']['received_od'];assert plan['object_hashes']=={k:v['object_sha256'] for k,v in a['objects'].items()}
    if ds!=[]:assert plan['fields']['q101']['recorded_missing_states']['a']['raw_value']=='a'
    build_governed_c11_projection(d)
    bad=copy.deepcopy(d);bad['response_slots'][0]['values'][0]['response_state']='INVALID_UNRESOLVED'
    with pytest.raises(m.SourceMappingMetadataError,match='CONTINUING_SLOT_RULE_CHANGED'):m.verify_received_od_projection(bad)
    with pytest.raises(m.SourceMappingMetadataError,match='CONTINUING_SELECTED_PARENT_EFFECT_MISMATCH'):received_guard(bad,doc,a)

@pytest.mark.parametrize('answer,error',[
    ({'alternative_discrimination':{'0':'Not sure'}},'UNSUPPORTED_ANSWER_SPACE'),
    ({'effective_alternatives':{}},'UNSUPPORTED_ANSWER_SPACE'),
    ({'effective_alternatives':{'1':{'literal_native_label':'Wrong'}},'special_states':{}},'ALTERNATIVE_NATIVE_MEANING'),
    ({'effective_alternatives':{'a':{'literal_native_label':"Don't know"}},'special_states':{}},'ALTERNATIVE_NATIVE_MEANING'),
    ({'effective_alternatives':{'1':{'literal_native_label':'Yes'}},'special_states':{'1.0':{}}},'DUPLICATE_ANSWER_CODE'),
    ({'effective_alternatives':{},'special_states':{'a':{},'.a':{}}},'DUPLICATE_ANSWER_CODE'),
    ({'effective_alternatives':{},'special_states':{'a':'untyped'}},'SPECIAL_STATE_SHAPE'),
])
def test_received_answer_boundary(answer,error):
    doc,row=typed();a=received_fixture(doc,row,answer)
    with pytest.raises(m.SourceMappingMetadataError,match=error):compile_received(doc,a)

def test_explicit_empty_received_partition_holds_not_inherits():
    doc,row=typed();a=received_fixture(doc,row,{'effective_alternatives':{},'special_states':{}});d=compile_received(doc,a)
    vals={v['raw_value']:v for v in d['response_slots'][0]['values']}
    assert vals[1.0]['response_state']=='INVALID_UNRESOLVED' and vals['a']['response_state']=='INVALID_UNRESOLVED'
    assert vals['a']['missing_state']=='FORMAT_EXTENDED_MISSING'
    assert doc['response_slots'][0]['values'][0]['response_state']=='SUBSTANTIVE_RESPONSE'
    m.verify_received_od_projection(d);received_guard(d,doc,a)

@pytest.mark.parametrize('mutation,error',[
    ('wrong-row','MEMBER_ROW'),('body-edit','OBJECT_IDENTITY'),('missing-rule','ACTIVE_OBJECT_CENSUS'),('lost-member','DEPENDENCY_ANTI_JOIN'),('wrong-source-pin','SOURCE_PIN'),('wrong-edition','DOCUMENTARY_EDITION'),('wrong-receipt','RECEIPT_SCOPE'),
])
def test_received_dependencies_refuse(mutation,error):
    doc,row=typed();a=received_fixture(doc,row,{'effective_alternatives':{'1':{'literal_native_label':'Yes'}},'special_states':{}});k=a['fields']['q101']['field_records']['D'];kw={}
    if mutation=='wrong-row':a['fields']['q101']['row']['note']='unreviewed change'
    elif mutation=='body-edit':a['objects'][k]['body']['limits'].append('unreviewed change')
    elif mutation=='missing-rule':a['objects'].pop(a['receipt']['body']['active_records']['D:rule:fixture:q101'])
    elif mutation=='lost-member':a['fields']['q101']['object_ids'].pop()
    elif mutation=='wrong-source-pin':kw['expected_source_sha256']='f'*64
    elif mutation=='wrong-edition':kw['expected_documentary_codebook_sha256']='f'*64
    elif mutation=='wrong-receipt':kw['expected_receipt_id']='stale'
    with pytest.raises(m.SourceMappingMetadataError,match=error):compile_received(doc,a,**kw)

@pytest.mark.parametrize('operation',['native_declaration_compile','semantic_compile','effective_projection'])
@pytest.mark.parametrize('lane',['metadata','received'])
def test_uniform_successor_operation_hold(operation,lane):
    doc,row=typed();row['uniform_contract']='GOLDDUST_ALIGNED_MINE_FIELD@1-candidate';row['uniformization_holds_json']=json.dumps([{'operation':operation,'reason':'EXACT_PENDING_EVIDENCE'}]);update_row(doc,row)
    with pytest.raises(m.SourceMappingMetadataError,match='UNIFORMIZATION_OPERATION_HELD'):
        if lane=='metadata':compile_(doc,row)
        else:compile_received(doc,received_fixture(doc,row,{'effective_alternatives':{},'special_states':{}}))

@pytest.mark.parametrize('holds',['null','{}','[{"operation":"unknown","reason":"bad"}]','[{"operation":"semantic_compile","reason":""}]'])
def test_uniform_successor_invalid_hold_refused(holds):
    doc,row=typed();row.update(uniform_contract='GOLDDUST_ALIGNED_MINE_FIELD@1-candidate',uniformization_holds_json=holds);update_row(doc,row)
    with pytest.raises(m.SourceMappingMetadataError,match='UNIFORMIZATION_HOLD'):compile_(doc,row)

def test_uniform_successor_explicit_no_hold():
    doc,row=typed();row.update(uniform_contract='GOLDDUST_ALIGNED_MINE_FIELD@1-candidate',uniformization_holds_json='[]');update_row(doc,row);assert byraw(compile_(doc,row))['a']['response_state']=='DK'
