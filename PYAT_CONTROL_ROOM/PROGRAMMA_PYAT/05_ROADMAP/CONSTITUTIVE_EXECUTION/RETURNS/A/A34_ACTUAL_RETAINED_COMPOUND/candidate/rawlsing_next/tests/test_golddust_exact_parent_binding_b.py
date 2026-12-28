"""Independent B: exact typed parent conservation at R13 admission. TEST_ONLY."""
import copy, hashlib, json
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.pre553_r157_projection_adapter import SourceConfig
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed, received_fixture, compile_received
from rawlsing_next.tests.test_pre553_source_mapping_metadata import _row
from tools.pyat_src04_original_preparation import verify_bound_effective_od

@pytest.mark.parametrize('original,altered', [(-9.0,-9),(0.0,-0.0)])
def test_exact_native_declaration_parent(tmp_path,original,altered):
    dec=[{'kind':'discrete','value':original}]
    labels={'1':'Yes',str(original):'No answer'}
    parent,_=typed('SAV','numeric',[],labels,[1.0,original,None])
    parent['physical_slots'][0]['missing_declarations']=dec
    parent['physical_slots'][1]['missing_declarations']=[]
    row=_row(labels={1.0:'Yes',original:'No answer'},kind='discrete',values=[original],dispositions={original:'NATIVE_USER_MISSING'})
    for v in parent['response_slots'][0]['values']:
        if v['raw_value']==original:
            v.update(missing_state='FORMAT_USER_MISSING_VALUE',source_missing_declaration=dec[0],response_state='MISSING')
    extraction=received_fixture(parent,row,{'effective_alternatives':{'1.0':{'literal_native_label':'Yes'}},'special_states':{str(original):{'native':True,'native_declared_missing':True,'effective_label':'No answer'}}})
    result=compile_received(parent,extraction)
    def write(name,d):
        p=tmp_path/name;b=json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode();p.write_bytes(b);return str(p),hashlib.sha256(b).hexdigest()
    ep,eh=write('extraction.json',extraction);pp,ph=write('parent.json',parent)
    profile=dict(effective_od_path=ep,effective_od_file_sha256=eh,effective_od_parent_path=pp,effective_od_parent_file_sha256=ph,qualified_config_canonical_sha256=m.canonical_sha256(result))
    assert verify_bound_effective_od(profile,SourceConfig(result))['fields']==2
    candidate=copy.deepcopy(result)
    candidate['physical_slots'][0]['missing_declarations'][0]['value']=altered
    assert result==candidate
    assert m.canonical_sha256(result)!=m.canonical_sha256(candidate)
    profile['qualified_config_canonical_sha256']=m.canonical_sha256(candidate)
    m.verify_received_od_projection(candidate)
    config=SourceConfig(candidate)
    with pytest.raises(m.SourceMappingMetadataError,match='CONTINUING_SELECTED_PARENT_EFFECT_MISMATCH'):
        verify_bound_effective_od(profile,config)
