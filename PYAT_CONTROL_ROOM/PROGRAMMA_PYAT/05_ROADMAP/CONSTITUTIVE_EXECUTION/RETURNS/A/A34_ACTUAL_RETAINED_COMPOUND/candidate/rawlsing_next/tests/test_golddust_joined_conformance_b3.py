"""Source-free continuing consumer tests; fixture-only receipt envelopes."""
import copy,json
import pytest
from rawlsing_next import pre553_source_mapping_metadata as m
from rawlsing_next.tests.test_golddust_typed_conformance_b2 import typed,received_fixture,compile_received

def fixture():
 doc,row=typed();row.update(uniform_contract='GOLDDUST_ALIGNED_MINE_FIELD@1-candidate',uniformization_holds_json='[]')
 orig={'earlier_distinction':{'1':'affirmation','a':'epistemic uncertainty'}}
 ans=copy.deepcopy(orig);ans.update(effective_alternatives={'1':{'literal_native_label':'Yes'}},special_states={'a':{'native':True,'native_declared_missing':True,'effective_label':"Don't know"}},unresolved_alternatives={},uniform_answer_projection={'original_answer_sha256':m.canonical_sha256(orig)})
 doc['physical_slots'][1]['missing_declarations']=[]
 return doc,row,ans

def test_joined_typed_received():
 doc,row,ans=fixture();d=compile_received(doc,received_fixture(doc,row,ans));m.verify_received_od_projection(d)
 assert {v['raw_value']:v['response_state'] for v in d['response_slots'][0]['values']}['a']=='DK'

def test_joined_explicit_unresolved():
 doc,row,ans=fixture();ans['unresolved_alternatives']['1']={'literal_native_label':'Yes','hold':'not represented'};ans['effective_alternatives'].clear()
 d=compile_received(doc,received_fixture(doc,row,ans));assert {v['raw_value']:v['response_state'] for v in d['response_slots'][0]['values']}[1.0]=='INVALID_UNRESOLVED'

@pytest.mark.parametrize('mut,err',[
 ('missing_projection','PREDECESSOR_REQUIRED'),('original_body','PREDECESSOR_BODY_CHANGED'),('missing_unresolved','DICTIONARIES_ABSENT'),('drop_label','CODE_CENSUS'),('overlap','CODE_CENSUS'),('wrong_unresolved_literal','UNRESOLVED_LITERAL'),('empty_hold','UNRESOLVED_LITERAL'),('wrong_special_literal','SPECIAL_LITERAL'),('wrong_positive_literal','ALTERNATIVE_LITERAL'),('foreign_code','CODE_CENSUS'),('unmarked','WITHOUT_CONTRACT')])
def test_joined_rehashed_invalid_partition(mut,err):
 doc,row,ans=fixture()
 if mut=='missing_projection':ans.pop('uniform_answer_projection')
 elif mut=='original_body':ans['earlier_distinction']['1']='altered'
 elif mut=='missing_unresolved':ans.pop('unresolved_alternatives')
 elif mut=='drop_label':ans['effective_alternatives'].clear()
 elif mut=='overlap':ans['unresolved_alternatives']['1']={'literal_native_label':'Yes','hold':'x'}
 elif mut in ('wrong_unresolved_literal','empty_hold'):
  ans['effective_alternatives'].clear();ans['unresolved_alternatives']['1']={'literal_native_label':'wrong' if mut=='wrong_unresolved_literal' else 'Yes','hold':'' if mut=='empty_hold' else 'held'}
 elif mut=='wrong_special_literal':ans['special_states']['a']['effective_label']='wrong'
 elif mut=='wrong_positive_literal':ans['effective_alternatives']['1']['literal_native_label']='wrong'
 elif mut=='foreign_code':ans['unresolved_alternatives']['99']={'literal_native_label':'foreign','hold':'held'}
 elif mut=='unmarked':row.pop('uniform_contract');row.pop('uniformization_holds_json')
 with pytest.raises(m.SourceMappingMetadataError,match=err):compile_received(doc,received_fixture(doc,row,ans))
