"""R87 independent callback-only derivative of exact H520 native test.
No owner module changes, no paid inference. Report absent eligible source truthfully.
"""
import os,hashlib,json,unittest,sys
from pathlib import Path
p=Path('tests/test_h509_received_care_reconstitution.py')
raw=p.read_bytes()
def need(v,msg):
    if not v:raise ValueError(msg)
need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='b994f170383a513a00821eed4067e0c22929b7d6','owner test blob')
s=raw.decode()
def replace(a,b):
    global s
    need(s.count(a)==1,'anchor:'+a)
    s=s.replace(a,b)
replace("for mode in ('accept','decline','no_prior','different_giver','forged','responded','responded_decline','responded_forged'):","for mode in ('responded','responded_decline'):")
replace("if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}","""if p['actor']['id']!='nadia':
                        if p['actor']['id']!='mother' or stage['phase']!='call':return {'task':task,'candidates':[]}
                        exp=p['experience'];cues=exp.get('perceived_cues',[])
                        rows=p.get('historically_possible_lived_affects',[])
                        want=os.environ['R87_ADULT_SOURCE']
                        ids={c['id'] for c in cues if (want=='CHILD' and c.get('source_actor')=='nadia' and c.get('kind')=='performed_signal') or (want=='OWN_CARE' and c.get('source_actor')=='mother' and c.get('kind')=='performed_care')}
                        matches=[q for q in rows if q.get('source_kind')=='RECEIVED_SIGN' and q.get('object_affect_ref') is None and q.get('current_cue_ref') in ids]
                        stage.setdefault('adult_packets',[]).append({'own_action':exp.get('own_action'),'status':exp.get('status'),'cues':[(c.get('kind'),c.get('source_actor')) for c in cues], 'eligible_signs':len(matches)})
                        if not matches or stage.get('adult_basis'):return {'task':task,'candidates':[]}
                        b=deepcopy(matches[0]);stage['adult_basis']=b
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'particular solicitation','personal_sense':'This actual encounter acquires significance for my participation.','course_orientation':'APPROACH'}]}""")
replace("aa=r.ledger.actor('nadia')[1];path=aa['evidence_paths'][-1]","""aa=r.ledger.actor('nadia')[1];path=aa['evidence_paths'][-1]
                        adult=r.ledger.actor('mother')[1];w=r.ledger.world()[1]
                        b=stage.get('adult_basis')
                        formed=[f for f in adult['forms'].values() if b and f.get('lived_affect',{}).get('basis')==b]
                        if b:
                            self.assertEqual(len(formed),1)
                            self.assertTrue(lived_affect_standing(materialize(adult,w),formed[0]))
                            self.assertEqual(b['actor'],'mother')
                            self.assertNotIn(formed[0]['id'],aa['forms'])
                        else:self.assertEqual(formed,[])
                        print('R87_RECIPROCAL',json.dumps({'mode':mode,'source':os.environ['R87_ADULT_SOURCE'],'adult_packets':stage.get('adult_packets',[]),'adult_formed':bool(formed),'adult_basis':b,'child_formed':mode=='responded','world_digest':hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()},sort_keys=True),flush=True)""")
ns={'__name__':'r87_derivative','os':os,'json':json,'hashlib':hashlib}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ns['ReceivedCareReconstitution'])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
