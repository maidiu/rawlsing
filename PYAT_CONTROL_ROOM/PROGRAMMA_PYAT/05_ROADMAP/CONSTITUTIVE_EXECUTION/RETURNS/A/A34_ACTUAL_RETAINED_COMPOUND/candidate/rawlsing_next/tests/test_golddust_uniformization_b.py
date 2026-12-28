"""Additional metadata-only court; never opens respondent source."""
import json
import pytest
from rawlsing_next.tests.test_pre553_source_mapping_metadata import _row,_config,_compile,_by_raw
from rawlsing_next.pre553_source_mapping_metadata import SourceMappingMetadataError,_codebook_declarations,_validate_declarations_against_physical,_codebook_labels
from rawlsing_next.pre553_physical_decoder import classify_physical_value
from tools.compile_source_mapping_successor import _read_codebook

@pytest.mark.parametrize('points', [[-9.,-7.],[-9.,-7.,-3.]])
def test_sav_disjoint_points(points):
    labels={p:'No answer' for p in points}; labels.update({-8.:'Actual category',1.:'Yes'})
    row=_row(labels=labels,kind='discrete',values=points,dispositions={p:'NATIVE_USER_MISSING' for p in points})
    row['native_missing_declarations_json']=json.dumps({'kind':'discrete','raw_type':len(points),'values':points})
    config=_config(tuple(labels),labels,response_states={p:'MISSING' for p in points})
    out=_compile(config,[row]); dec=out.document['physical_slots'][0]['missing_declarations']
    assert len(dec)==len(points)
    for p in points: assert classify_physical_value(p,tuple(dec))[0].value=='FORMAT_USER_MISSING_VALUE'
    assert classify_physical_value(-8.,tuple(dec))[0].value=='OBSERVED_STORAGE_VALUE'
    assert _by_raw(out)[-8.]['response_state']=='SUBSTANTIVE_RESPONSE'

@pytest.mark.parametrize('raw,values',[(2,[-9]),(3,[-9,-9,-7]),(2,[-9,-9]),(True,[-9]),(4,[-9,-8,-7,-6])])
def test_bad_discrete(raw,values):
    row=_row(kind='discrete',values=values); row['native_missing_declarations_json']=json.dumps({'kind':'discrete','raw_type':raw,'values':values})
    with pytest.raises(SourceMappingMetadataError): _codebook_declarations(row,'q101')

def test_explicit_empty_conflicts():
    d=({'kind':'discrete','value':-9.},)
    with pytest.raises(SourceMappingMetadataError,match='CODEBOOK_PHYSICAL_MISSING_DECLARATION_CONFLICT'):
        _validate_declarations_against_physical({'missing_declarations':[]},'q101',d)
    _validate_declarations_against_physical({'missing_declarations':None},'q101',d)

@pytest.mark.parametrize('value',['{"1":"yes","1":"no"}','{"1":"yes","1.0":"no"}'])
def test_duplicate_labels(value):
    row=_row();row['native_value_labels_json']=value
    with pytest.raises(SourceMappingMetadataError): _codebook_labels(row,'q101')

@pytest.mark.parametrize('body',['var_name,var_name\nx,y\n','var_name,extra\nx\n','var_name\nx,y\n'])
def test_csv_shape(tmp_path,body):
    p=tmp_path/'x.csv';p.write_text(body)
    with pytest.raises(SystemExit): _read_codebook(p)

@pytest.mark.parametrize('disposition,label,error',[('NATIVE_LABEL_SPECIAL__DECLARATION_DISAGREES__HELD','Yes','CODEBOOK_HELD_DISPOSITION_REQUIRES_EXACT_ISSUE'),('ELICITED_UNCERTAINTY_NOT_USER_MISSING','Not sure','CODEBOOK_UNSUPPORTED_ELICITED_UNCERTAINTY')])
def test_explicit_science_not_silently_emitted(disposition,label,error):
    row=_row(labels={0.:label,1.:'Yes'},dispositions={0.:disposition})
    with pytest.raises(SourceMappingMetadataError,match=error):_compile(_config((0.,1.),{0.:label,1.:'Yes'}),[row])
