"""R88 independent continuation derivative of exact H520 native test.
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
replace("for mode in ('accept','decline','no_prior','different_giver','forged','responded','responded_decline','responded_forged'):","for mode in ('responded',):")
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
# Add one later actual independently planned call, with optional adult policy
# responding only to a currently recruited own acquired form, never arm label.
replace("if mode.startswith('responded') and p.get('actor',{}).get('id')=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'CARE'}","""if p.get('actor',{}).get('id')=='mother' and p.get('requesting_actor')=='nadia':
                            if stage['phase']=='follow':
                                recruited=p.get('situated',{}).get('recruited',[])
                                forms=[f for f in recruited if f.get('lived_affect',{}).get('basis')==stage.get('adult_basis') and stage.get('adult_basis') is not None]
                                stage['follow_adult']={'recruited':[(f['id'],f.get('lived_affect',{}).get('course_orientation')) for f in forms],'options':[o['action'] for o in p['options']],'requester':p['requesting_actor']}
                                chosen='CARE' if any(f['lived_affect']['course_orientation']=='APPROACH' for f in forms) and 'CARE' in stage['follow_adult']['options'] else 'WAIT'
                                stage['follow_adult']['choice']=chosen
                                return {'task':task,'action':chosen}
                            return {'task':task,'action':'CARE'}""")
replace("if p.get('actor',{}).get('id')=='nadia' and stage['phase']=='call':","if p.get('actor',{}).get('id')=='nadia' and stage['phase'] in ('call','follow'):")
replace(";self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')","\n                            if stage['phase']=='call':self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')")
replace("if stage['phase']=='acquire':","if stage['phase']=='follow':return {'task':task,'candidates':[]}\n                    if stage['phase']=='acquire':")
replace("'course_orientation':'APPROACH'}]}\n                    if stage['phase']=='follow'","'course_orientation':os.environ['R88_ORIENTATION']} ]}\n                    if stage['phase']=='follow'")
replace("self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')","""self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
                        stage['phase']='follow'
                        delay=int(os.environ['R88_DELAY'])
                        if delay:r.background(delay,[])
                        adult=r.ledger.actor('mother')[1];w=r.ledger.world()[1];child=r.ledger.actor('nadia')[1]
                        forms=[v for v in adult['forms'].values() if stage.get('adult_basis') is not None and v.get('lived_affect',{}).get('basis')==stage['adult_basis']]
                        view=compose(materialize(adult,w),actor_access(adult,w))
                        active=[v['id'] for v in view.recruited]
                        cut_standing=None;cut_active=None
                        if forms:
                            form=forms[0];self.assertTrue(lived_affect_standing(materialize(adult,w),form))
                            cut=deepcopy(adult)
                            basis=form['lived_affect']['basis']
                            cut['evidence_paths']=[v for v in cut['evidence_paths'] if v.get('experience_ref')!=basis['current_experience_ref']]
                            cut_standing=lived_affect_standing(materialize(cut,w),form)
                            cut_active=form['id'] in [v['id'] for v in compose(materialize(cut,w),actor_access(cut,w)).recruited]
                            self.assertFalse(cut_standing);self.assertFalse(cut_active)
                        before={'clock':w['clock'],'body':deepcopy(child['body']),'care_count':len(child.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()}
                        result=r.step('nadia')
                        child2=r.ledger.actor('nadia')[1];adult2=r.ledger.actor('mother')[1];w2=r.ledger.world()[1]
                        decision=stage.get('follow_adult')
                        self.assertIsNotNone(decision)
                        self.assertEqual(result['attempt'],'SIGNAL')
                        self.assertEqual(result['status'],'PERFORMED' if decision['choice']=='CARE' else 'PARTIAL')
                        self.assertEqual(bool(decision['recruited']),bool(forms and forms[0]['id'] in active))
                        after={'clock':w2['clock'],'body':child2['body'],'care_count':len(child2.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w2,sort_keys=True).encode()).hexdigest()}
                        if decision['choice']=='CARE':self.assertGreater(after['care_count'],before['care_count'])
                        else:self.assertEqual(after['care_count'],before['care_count'])
                        print('R88_FOLLOW',json.dumps({'source':os.environ['R87_ADULT_SOURCE'],'orientation':os.environ['R88_ORIENTATION'],'delay':delay,'adult_form':forms[0]['id'] if forms else None,'active_before':bool(forms and forms[0]['id'] in active),'cut_standing':cut_standing,'cut_active':cut_active,'decision':decision,'status':result['status'],'before':before,'after':after},sort_keys=True),flush=True)""")

ns={'__name__':'r87_derivative','os':os,'json':json,'hashlib':hashlib}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ns['ReceivedCareReconstitution'])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
