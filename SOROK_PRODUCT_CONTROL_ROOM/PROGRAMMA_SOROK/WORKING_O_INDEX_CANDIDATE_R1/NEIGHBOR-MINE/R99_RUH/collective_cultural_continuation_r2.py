"""R99: actual collective capacity -> cultural reception -> embodied practice -> renewed acquisition.
Exact C10 owner derivative joined with H29 collective opening. No fabricated receipts.
"""
import hashlib,pathlib,unittest,sys
def gitblob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
p,=[p for p in pathlib.Path('tests').glob('test_*.py') if gitblob(p)=='d44eb0a3dd6540490b14ed72c4e20fece4b7d6d6']
h,=[p for p in pathlib.Path('tests').glob('test_*.py') if gitblob(p)=='059447567fa8c2eb480bebaef262546f289d40e7']
print('R99_PIN',p,h,flush=True)
s=p.read_text()
changes=[
("world['sites']['hall'].update(access='public',stock=8,material_use_grants=['teacher'])","world['sites']['hall'].update(access='controlled',admitted=['nadia','adult','teacher'],stock=8,material_use_grants=['teacher'])"),
("from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND","from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND, finite_hall_state"),
("for places,admit in ((2,True),(2,False),(1,False)):","for places,admit,quorum in ((2,True,True),(2,False,True),(1,False,True),(2,False,False)):"),
("with self.subTest(places=places,admit=admit):","with self.subTest(places=places,admit=admit,quorum=quorum):"),
("rows.append(self.arm(Path(d)/f'{places}-{admit}.db',places,admit))","rows.append(self.arm(Path(d)/f'{places}-{admit}-{quorum}.db',places,admit,quorum))"),
("self.assertEqual(len(rows),3)","self.assertEqual(len(rows),4)"),
("['PRACTICE','WAIT','WAIT']","['PRACTICE','WAIT','WAIT','WAIT']"),
("def arm(self,db,places,admit):","def arm(self,db,places,admit,quorum):"),
("if who=='adult' and stage=='occupy':","if stage=='collective-first' and who=='adult':return {'task':task,'action':'SIGN_HALL_PETITION'}\n                if stage=='collective-second' and who=='teacher':return {'task':task,'action':'SIGN_HALL_PETITION' if quorum else 'WAIT'}\n                if who=='adult' and stage=='occupy':"),
("charter={'id':'hall:practice','source_ref':'fiction:c10-finite-cultural-place','duration_ticks':30,'concurrent_places':places}","board['petition_procedure'].update(public_window_ticks=12,source_ref='fiction:c10-finite-cultural-place',posted_at=['hall','home'])\n            charter={'id':'hall:practice','source_ref':'fiction:c10-finite-cultural-place','duration_ticks':30,'concurrent_places':1}\n            if places==2:charter['collective_capacity']={'procedure_ref':board['petition_procedure']['id'],'extra_places':1}"),
("'means':['SING'],'status':'active'","'means':['SING','SIGN_HALL_PETITION'],'status':'active'"),
("'means':['MAKE_SPACE','SPEAK','MAKE_OBJECT'],'status':'active'","'means':['MAKE_SPACE','SPEAK','MAKE_OBJECT','SIGN_HALL_PETITION'],'status':'active'"),
("{'structural':spec,'charter':charter}","{'structural':spec,'charter':charter,'petition':board['petition_procedure']}"),
("self.assertEqual([q['actor'] for q in openings()],['adult'])","self.assertEqual([q['actor'] for q in openings()],['adult'])\n            incumbent=deepcopy(openings()[0]);self.assertIsNone(finite_hall_state(w())['active'])\n            ctl['stage']='collective-first';x=r.step('adult');self.assertEqual((x['attempt'],x['status']),('SIGN_HALL_PETITION','PERFORMED'))\n            self.assertIsNone(finite_hall_state(w())['active'])\n            ctl['stage']='collective-second';x=r.step('teacher');self.assertEqual((x['attempt'],x['status']),('SIGN_HALL_PETITION' if quorum else 'WAIT','PERFORMED'))\n            policy_record=finite_hall_state(w())['active'];self.assertEqual(bool(policy_record),quorum)\n            if quorum:self.assertEqual(set(policy_record['objective_signer_refs']),{'adult','teacher'})\n            self.assertEqual(openings(),[incumbent])"),
("['adult','nadia'] if places==2 else ['adult']","['adult','nadia'] if places==2 and quorum else ['adult']"),
("allowed=places==2","allowed=places==2 and quorum\n            self.assertEqual(openings()[0],incumbent)\n            if allowed:self.assertEqual(openings()[1]['collective_policy_ref'],policy_record['id'])"),
("return {'places':places,'admit':admit,","return {'places':places,'admit':admit,'quorum':quorum,'incumbent_conserved':True,")
]
for old,new in changes:
    if s.count(old)!=1:raise ValueError('ANCHOR '+old)
    s=s.replace(old,new)
ns={'__name__':'r99_c10_derivative'}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.TestSuite([ns['CulturalInstitutionalAfterlife']('test_actual_acquired_purpose_meets_finite_place')])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
