"""Organizational integrity only. No organism runtime, semantic calls or research court."""
import copy,hashlib,json,pathlib,sys,tempfile,unittest,zipfile
from build_r2 import build
from build_composition import BASE,H
from nahag import verified,query,overview,sculpt,brief
ROOT=pathlib.Path(__file__).parent
DB=pathlib.Path(sys.argv[1]);OWNER=pathlib.Path(sys.argv[2])
class NAHAG(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.v=json.loads((ROOT/'COMPOSITION.json').read_text());cls.r1=json.loads((ROOT/'history/R1/COMPOSITION.json').read_text());verified(cls.v,DB,OWNER)
 def test_predecessor_conserved(self):
  for k in ('nodes','native','owner_sources'):
   for i,r in self.r1[k].items():self.assertEqual(self.v[k][i],r)
  self.assertEqual(self.v['edges'][:len(self.r1['edges'])],self.r1['edges'])
  for k,r in self.r1['front_membership_projection'].items():
   self.assertEqual(self.v['front_membership_projection'][k]['version'],r['version']);self.assertEqual(self.v['front_membership_projection'][k]['original_member_count'],r['original_member_count'])
   for i,p in r['selected_members'].items():self.assertEqual(self.v['front_membership_projection'][k]['selected_members'][i],p)
 def test_lossless_investigation(self):
  with zipfile.ZipFile(ROOT/'history/NAHAG_R1_20261207.zip') as z:
   m=json.loads(z.read('MANIFEST.json'))
   for n,p in m['payloads'].items():self.assertEqual(H(z.read(n)),p['sha256']);self.assertEqual((ROOT/'history/R1'/n).read_bytes(),z.read(n))
   for n in ('RUH_THROUGH_DUNYA.md','RUH_THROUGH_DUNYA.docx'):self.assertEqual((ROOT/'investigations'/n).read_bytes(),z.read(n))
 def test_balanced_default_and_explicit_investigation(self):
  keys={x['id'] for x in overview(self.v)['navigation']};self.assertTrue({'EMBODIED_LIFE','PARTICULAR_COMPANY','OPEN_ENDS','CULTURAL_LIFE','CONTINUING_TIME','LIVING_PARTICULARITY'}<=keys);self.assertNotIn('FINITE_HORIZON',keys);self.assertIn('FINITE_HORIZON',{x['id'] for x in overview(self.v,True)['navigation']});self.assertIn('REFLEXIVE',{x['id'] for x in query(self.v,'WISDOM_CLOSURE','up',2)['nodes']})
 def test_bidirectional(self):
  ids={x['id'] for x in query(self.v,'EMERGING_MOTIVES','both',2)['nodes']};self.assertIn('OPEN_ENDS',ids);self.assertTrue(any(x.startswith('OWNER:H48:') for x in ids))
  i=next(k for k,r in self.v['owner_sources'].items() if r['symbol']=='project_trial_horizons');self.assertIn('EMERGING_MOTIVES',{x['id'] for x in query(self.v,i,'both',2)['nodes']})
 def test_sculpting_routes(self):
  q=sculpt(self.v,'OPEN_ENDS',3);ids={x['candidate_region']['id'] for x in q['candidate_intervention_regions']};self.assertTrue({'CULTURAL_LIFE','SENSORY_LIFE','PARTICULAR_COMPANY'}<=ids)
  for row in q['candidate_intervention_regions']:
   self.assertEqual(row['path_to_manifestation'][0]['from'],row['candidate_region']['id']);self.assertEqual(row['path_to_manifestation'][-1]['to'],'OPEN_ENDS');self.assertTrue(row['local_surfaces'])
   self.assertTrue(all(e['qualification'] for e in row['path_to_manifestation']))
  for r in self.v['sculpting_routes']:
   for a,b in zip(r['via'],r['via'][1:]):self.assertTrue(any(e['from']==a and e['to']==b for e in self.v['edges']),(a,b))
 def test_adverse_and_missing_preserved(self):
  r=brief(self.v,'TRANSFORMATION:R87:MINE_B32:actual_address_focal_reception_tail');self.assertEqual(r['adequacy'],'partial');self.assertIn('adverse',r['demonstrated_scope']);self.assertTrue(r['remaining'])
  r=brief(self.v,'TRANSFORMATION:R87:A26_RIGHTS_ENDINGS:organized_life_cessation');self.assertIn('NOT DISCHARGED',r['remaining'])
  q=query(self.v,'REFLEXIVE','both',2,qualifications=['REQUIRED_JOIN']);self.assertTrue(q['edges']);self.assertTrue(all(e['qualification']=='REQUIRED_JOIN' for e in q['edges']))
 def test_refusals_and_conservation(self):
  for f in [lambda:query(self.v,'missing'),lambda:query(self.v,'OPEN_ENDS',depth=5),lambda:query(self.v,'OPEN_ENDS',types=['invalid']),lambda:sculpt(self.v,'FINITE_HORIZON'),lambda:sculpt(self.v,'OPEN_ENDS',depth=0)]:
   with self.assertRaises(ValueError):f()
  v=copy.deepcopy(self.v);v['edges'][-1]['qualification']='BOUNDED_EXISTING'
  with self.assertRaisesRegex(ValueError,'VIEW_NOT_EXACT_RECONSTRUCTION'):verified(v,DB,OWNER)
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'db';p.write_bytes(b'invalid')
   with self.assertRaisesRegex(ValueError,'STALE_NATIVE_BASE'):build(p,OWNER)
  self.assertEqual(H(DB.read_bytes()),BASE)
if __name__=='__main__':unittest.main(argv=[sys.argv[0]])
