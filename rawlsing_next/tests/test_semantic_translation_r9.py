import json,pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed

def fixture(label, disposition, legacy, ds=()):
    doc,row=typed('SAV','numeric',list(ds),{'1':label},[1.0,None])
    row.update(uniformization_holds_json='[]',uniform_contract='GOLDDUST_ALIGNED_MINE_FIELD@1-candidate', legacy_special_state_dispositions_json=json.dumps({'1':legacy}),special_state_dispositions_json=json.dumps({'1':disposition}))
    return doc,row

@pytest.mark.parametrize('label,disposition,legacy,state',[
 ('Not sure','EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING','Not sure','DK'),
 ('decline to answer','ELICITED_REFUSAL_NOT_USER_MISSING','REFUSAL_NOT_NATIVE_USER_MISSING','REFUSAL')])
def test_exact_literal(label,disposition,legacy,state):
    doc,row=fixture(label,disposition,legacy)
    out,_=m._compile_response_slot(doc['response_slots'][0],doc['physical_slots'][0],row)
    assert out['values'][0]['response_state']==state
    assert out['values'][0]['missing_state']=='OBSERVED_STORAGE_VALUE'

@pytest.mark.parametrize('legacy',['','wrong role'])
def test_predecessor_required(legacy):
    doc,row=fixture('Not sure','EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING',legacy)
    with pytest.raises(m.SourceMappingMetadataError,match='EXPLICIT_NATIVE_DISPOSITION_PREDECESSOR_REQUIRED'):
        m._compile_response_slot(doc['response_slots'][0],doc['physical_slots'][0],row)

def test_fused_not_equivalent():
    doc,row=fixture('Not sure or refused','EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING','Not sure')
    with pytest.raises(m.SourceMappingMetadataError,match='CODEBOOK_UNSUPPORTED_EXPLICIT_EPISTEMIC'):
        m._compile_response_slot(doc['response_slots'][0],doc['physical_slots'][0],row)

def test_unqualified_label_not_promoted():
    assert m._explicit_literal_state('Not sure',None) is None
    assert m._explicit_literal_state('decline to answer',None) is None
    assert m._semantic_state_from_exact_label('Not sure',declared_missing=True,disposition='EXACT_EPISTEMIC_NOT_SURE_NOT_USER_MISSING')[0]!='DK'
