import json, unittest, pathlib
import cei_slice as a
ROOT=pathlib.Path(__file__).resolve().parents[1]
class B02Court(unittest.TestCase):
 def test_duplicate_json_fields(self):
  for r in (b'{"id":"a","id":"b"}\n',b'{"id":"a","nested":{"x":1,"x":2}}\n'):
   with self.assertRaisesRegex(ValueError,'DUPLICATE_JSON_MEMBER'):a.load(r,'id',a.blob(r))
 def test_nonfinite(self):
  for num in (b'NaN',b'Infinity',b'-Infinity'):
   r=b'{"id":"a","v":'+num+b'}\n'
   with self.assertRaisesRegex(ValueError,'NONFINITE_JSON_NUMBER'):a.load(r,'id',a.blob(r))
 def test_type_conservation(self):
  x=b'{"id":"a","v":true}\n';y=b'{"id":"a","v":1}\n'
  self.assertEqual(a.delta(a.load(x,'id',a.blob(x)),a.load(y,'id',a.blob(y)))['changed'],['a'])
 def test_actual_pinned_registers(self):
  expected=[68,50,49,32]
  for (n,(k,old,new)),count in zip(a.TABLES.items(),expected):
   ar=(ROOT/'cuts'/a.BASE/n).read_bytes();br=(ROOT/'cuts'/a.CANDIDATE/n).read_bytes();x=a.load(ar,k,old);y=a.load(br,k,new)
   self.assertEqual(len(a.delta(x,y)['changed']),count);self.assertEqual(b''.join(v[0] for v in y.values()),br)
   self.assertEqual(a.field_summary(x,y)['replaced'],dict(zip(a.TABLES,[0,0,39,21]))[n]);self.assertEqual(a.field_summary(x,y)['removed'],0)
  y=a.load((ROOT/'cuts'/a.CANDIDATE/'CURRENT_SEAM_STATES.jsonl').read_bytes(),'edge_id',a.TABLES['CURRENT_SEAM_STATES.jsonl'][2]); total=0
  for key in a.SLICE:
   out=a.project(y[key],'BUILD', 'SRC04');s=y[key][1]['functional_succession_r3'];self.assertEqual(out['frontier'],s['frontier']);self.assertEqual(out['candidate_scope'],s['scope']);self.assertEqual(out['receipts'],s['receipts']);self.assertFalse(out['execution_authorized']);total+=len(out['frontier'])
  self.assertEqual(total,27);c=a.project(y['S-C11'],'BUILD','SRC04');self.assertIn('FORGE_PAUSED_BY_USER',c['source_specific']['record']['holds_by_mode']['query']);self.assertFalse(c['field_authority_input_disposition']['operational_selection']);self.assertEqual(c['golddust']['frontier_grade'],'RECORDED_HISTORICAL_METADATA_NOT_LIVE_SELECTION')
  self.assertEqual(a.project(y['S-C11'],'BUILD','ABSENT')['source_specific']['grade'],'NO_RECORD_AT_THIS_CUT_NOT_DENIAL')
if __name__=='__main__':unittest.main()
