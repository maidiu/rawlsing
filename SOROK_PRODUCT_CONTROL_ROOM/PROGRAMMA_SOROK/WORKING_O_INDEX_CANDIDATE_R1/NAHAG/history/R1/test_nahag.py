import json,pathlib,sys,unittest,copy,tempfile
from nahag import verified,query
from build_composition import build,H,BASE
ROOT=pathlib.Path(__file__).parent
DB=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path('/mnt/data/r20_readonly.sqlite')
OWNER=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else pathlib.Path('/mnt/data/H48_M1_return.zip')
class NAHAG(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.v=json.loads((ROOT/'COMPOSITION.json').read_text());verified(cls.v,DB,OWNER)
 def test_reverse_forward(self):
  v=self.v; q=query(v,'WISDOM_CLOSURE','up',2);ids={n['id'] for n in q['nodes']};self.assertIn('REFLEXIVE',ids);self.assertIn('ACQUISITION',ids);self.assertTrue(any(x.startswith('OWNER:H48:') for x in {n['id'] for n in query(v,'WISDOM_CLOSURE','both',2)['nodes']}));self.assertTrue(all(e['qualification'] for e in q['edges']));self.assertIn('WISDOM_CLOSURE',{n['id'] for n in query(v,'REFLEXIVE','down',1)['nodes']})
 def test_required_not_claimed(self):
  q=query(self.v,'REFLEXIVE','both',2,qualifications=['REQUIRED_JOIN']);self.assertGreater(len(q['edges']),0);self.assertTrue(all(e['qualification']=='REQUIRED_JOIN' for e in q['edges']))
 def test_nonexistent_and_bounds(self):
  for args in [('no-node',),('REFLEXIVE','both',5),('REFLEXIVE','both',2,['fake'])]:
   with self.assertRaises(ValueError):query(self.v,*args)
 def test_stale_and_forged_refused(self):
  v=copy.deepcopy(self.v);i=next(iter(v['native']));v['native'][i]['version']='forged'
  with self.assertRaisesRegex(ValueError,'VIEW_NOT_EXACT_RECONSTRUCTION'):verified(v,DB,OWNER)
  with tempfile.TemporaryDirectory() as d:
   f=pathlib.Path(d)/'db';f.write_bytes(b'not R20')
   with self.assertRaisesRegex(ValueError,'STALE_NATIVE_BASE'):build(f,OWNER)
 def test_no_mutation(self):self.assertEqual(H(DB.read_bytes()),BASE)
if __name__=='__main__':unittest.main(argv=[sys.argv[0]])
