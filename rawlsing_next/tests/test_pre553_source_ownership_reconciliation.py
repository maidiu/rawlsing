import copy
import pytest
from rawlsing_next.pre553_source_mapping_metadata import (
    reconcile_ownership_memberships, compile_coordinate_physical_holds,
    SourceMappingMetadataError)
from rawlsing_next.pre553_physical_decoder import PhysicalCell, PhysicalMissingState as S
from rawlsing_next.pre553_source_backed_c11_facade import physical_value_binding_key

def cell(raw, state, declaration=None, row=1, name='q', ordinal=7):
    return PhysicalCell(row,ordinal,name,raw,state,declaration)

def test_physical_holds_are_exact_and_idempotent():
    section={'slot':{'ordinal':7,'name':'q'},'copy_observed_raw':True,'values':[]}
    original=copy.deepcopy(section)
    inputs=[cell(1.25,S.OBSERVED_STORAGE_VALUE),cell(-2.,S.FORMAT_USER_MISSING_VALUE,{'kind':'discrete','value':-2.}),cell(-2.,S.FORMAT_USER_MISSING_VALUE,{'kind':'discrete','value':-2.},2),cell(None,S.SYSTEM_MISSING),cell(-1.5,S.FORMAT_USER_MISSING_RANGE,{'kind':'range','lo':-3.,'hi':-1.})]
    result=compile_coordinate_physical_holds(section,inputs)
    assert section==original
    assert len(result['values'])==3
    assert all(x['coordinate_state']=='INVALID_UNRESOLVED' and x['canonical_value'] is None for x in result['values'])
    assert {physical_value_binding_key(x['raw_value'],x['missing_state'],x['source_missing_declaration']) for x in result['values']}=={physical_value_binding_key(x.raw_value,x.missing_state,x.source_missing_declaration) for x in inputs if x.missing_state!=S.OBSERVED_STORAGE_VALUE}
    assert compile_coordinate_physical_holds(result,reversed(inputs))==result
    assert compile_coordinate_physical_holds(section,reversed(inputs))==result

def test_existing_binding_wins():
    old={'raw_value':-2.,'missing_state':S.FORMAT_USER_MISSING_VALUE.value,'source_missing_declaration':{'kind':'discrete','value':-2.},'coordinate_state':'MISSING','canonical_value':None,'extra_authority_refs':[]}
    section={'slot':{'ordinal':7,'name':'q'},'copy_observed_raw':True,'values':[old]}
    assert compile_coordinate_physical_holds(section,[cell(-2.,S.FORMAT_USER_MISSING_VALUE,old['source_missing_declaration'])])==section

@pytest.mark.parametrize('section,cells,reason',[
    ({'slot':{'ordinal':7,'name':'q'}},[],'COORDINATE_RAW_COPY_NOT_QUALIFIED'),
    ({'slot':{'ordinal':7,'name':'q'},'copy_observed_raw':True},[cell(None,S.SYSTEM_MISSING,name='other')],'COORDINATE_PHYSICAL_WITNESS_SLOT_MISMATCH'),
    ({'slot':{'ordinal':7,'name':'q'},'copy_observed_raw':True},[cell(b'x',S.PHYSICAL_STATE_UNKNOWN)],'COORDINATE_PHYSICAL_HOLD_NOT_JSON_REPRESENTABLE'),
])
def test_refusals(section,cells,reason):
    with pytest.raises(SourceMappingMetadataError,match=reason):compile_coordinate_physical_holds(section,cells)


def test_wrong_bridge_pin_refused_before_config_use():
    with pytest.raises(SourceMappingMetadataError,match="OWNERSHIP_BRIDGE_PIN_MISMATCH"):
        reconcile_ownership_memberships({},b"{}",expected_bridge_sha256="0"*64)
