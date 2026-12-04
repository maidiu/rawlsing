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


def test_whole_roster_hold_collection_and_application(monkeypatch):
    # Isolate the common collector against generated carrier-reader blocks.
    # Native archive tests separately exercise real receipts and schema validation.
    from dataclasses import asdict
    from rawlsing_next import pre553_country_numeric_carrier as carrier
    from rawlsing_next import pre553_r157_projection_adapter as adapter
    from rawlsing_next.pre553_source_mapping_metadata import (
        collect_carrier_coordinate_holds, apply_carrier_coordinate_holds, canonical_sha256)
    monkeypatch.setattr(adapter, 'validate_source_config', lambda document: None)
    doc={'binding':{'identity_class':'ORIGINAL_SOURCE','source_sha256':'a'*64,'row_count':3},
         'physical_slots':[{'ordinal':1,'name':'partition'},{'ordinal':2,'name':'measure'},{'ordinal':3,'name':'unowned'}],
         'coordinate_slots':[{'slot':{'ordinal':2,'name':'measure'},'copy_observed_raw':True,'values':[]}],
         'config_revision':1,'evidence':{'pinned_inputs':[]},'authority':{'preserved':True}}
    slots=doc['physical_slots'][1:]
    receipts=[carrier.CountryReceipt('a'*64,'b'*64,3,'partition',carrier.canonical_json(carrier._CODEC.encode(float(i))),n,'c'*64,1) for i,n in [(1,2),(2,1)]]
    pairs=list(zip(['first','second'],receipts))
    calls=[]
    class Column:
        def __init__(self,rows):
            self.row_ordinals=rows;self.codes=(0,)*len(rows)
        def cell_at(self,offset,ordinal,name):
            calls.append((ordinal,offset))
            return cell(None,S.SYSTEM_MISSING,row=self.row_ordinals[offset],name=name,ordinal=ordinal)
    class Reader:
        variables={1:'partition',2:'measure',3:'unowned'}
        def __init__(self,path,receipt,*,require_current):
            assert require_current() is True;self.path=path
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def iter_columns(self,*names):
            rows=(1,2) if self.path=='first' else (3,)
            yield {n:Column(rows) for n in names}
    monkeypatch.setattr(carrier,'CountryReader',Reader)
    def receipt_pin(pairs):return canonical_sha256(sorted([asdict(r) for _,r in pairs],key=lambda r:r['country_key']))
    opts=dict(selected_slots=slots,expected_config_sha256=canonical_sha256(doc),expected_receipts_sha256=receipt_pin(pairs),partition_variable='partition',require_current=lambda:True)
    report=collect_carrier_coordinate_holds(doc,pairs,**opts)
    assert report['rows']==3 and report['nonobserved_counts']=={'measure':3,'unowned':3}
    assert len(calls)==4 and all(len(v)==1 for v in report['bindings'].values())
    assert collect_carrier_coordinate_holds(doc,reversed(pairs),**opts)==report
    with pytest.raises(SourceMappingMetadataError,match='COORDINATE_INCOMPLETE_SOURCE_ROSTER'):
        collect_carrier_coordinate_holds(doc,pairs[:1],**(opts|{'expected_receipts_sha256':receipt_pin(pairs[:1])}))
    from dataclasses import replace
    mixed = [pairs[0], (pairs[1][0], replace(pairs[1][1], metadata_digest="d"*64))]
    before = len(calls)
    with pytest.raises(SourceMappingMetadataError, match="COORDINATE_SOURCE_METADATA_DIGEST_MISMATCH"):
        collect_carrier_coordinate_holds(doc, mixed, **(opts|{"expected_receipts_sha256":receipt_pin(mixed)}))
    assert len(calls) == before
    apply_opts=dict(expected_config_sha256=canonical_sha256(doc),expected_report_sha256=canonical_sha256(report),expected_receipts_sha256=receipt_pin(pairs))
    result=apply_carrier_coordinate_holds(doc,report,**apply_opts)
    assert result['added_bindings']==1 and result['unconsumed_slots']==['unowned']
    assert result['document']['authority']==doc['authority'] and doc['coordinate_slots'][0]['values']==[]
    again=apply_carrier_coordinate_holds(result['document'],report,**(apply_opts|{'expected_config_sha256':canonical_sha256(result['document'])}))
    assert again['added_bindings']==0 and again['document']==result['document']
    bad=copy.deepcopy(report);bad['bindings']['measure'][0]['coordinate_state']='OBSERVED_COORDINATE'
    with pytest.raises(SourceMappingMetadataError,match='COORDINATE_REPORT_NOT_PHYSICAL_HOLD'):
        apply_carrier_coordinate_holds(doc,bad,**(apply_opts|{'expected_report_sha256':canonical_sha256(bad)}))
