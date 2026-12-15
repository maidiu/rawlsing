"""R88 independent prior work-care plus reciprocal development derivative of exact H520 native test.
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

# Add genuine selected work and care before the child's first authored call.
replace("if task=='actor_attempt':","""if task=='actor_attempt':
                        if p['actor']['id']=='mother' and stage['phase'] in ('prior_work','later','adult_later') and not p.get('requesting_actor'):
                            op='WORK' if stage['phase']=='prior_work' else 'CARE'
                            rows=[o for o in p.get('practical_options',[]) if o.get('operation')==op and o.get('project_id')==('work' if op=='WORK' else 'care')]
                            if op=='CARE':rows=[o for o in rows if o.get('world_request',{}).get('addressed_party_ref')=='nadia']
                            if stage['phase']=='adult_later':
                                forms=p.get('situated',{}).get('recruited',[])
                                prior=any(f['id']=='work_care' for f in forms)
                                new=[f for f in forms if stage.get('adult_basis') is not None and f.get('lived_affect',{}).get('basis')==stage['adult_basis']]
                                stage['later_choice']={'prior':prior,'new':[(f['id'],f['lived_affect']['course_orientation']) for f in new],'care_options':len(rows)}
                                if not (prior and any(f['lived_affect']['course_orientation']=='APPROACH' for f in new)):
                                    return {'task':task,'action':'WAIT'}
                            self.assertTrue(rows)
                            return {'task':task,'practical_option_id':rows[0]['option_id']}""")
replace("if p['actor']['id']!='mother' or stage['phase']!='call':return {'task':task,'candidates':[]}","""if p['actor']['id']=='mother' and stage['phase']=='later':
                            rows=p.get('historically_possible_work_care_concerns',[])
                            self.assertEqual(len(rows),1)
                            o=rows[0];stage['work_care_offer']=deepcopy(o)
                            if os.environ['R88_PRIOR']=='NONE':return {'task':task,'candidates':[]}
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','work_care_basis_ref':o['id'],
                                'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[o['care_sign_ref'],o['recipient_presence_ref']],'prior_episode_refs':[o['work_episode_ref']],'source_form_refs':[]},
                                'form':{'id':'work_care','kind':'TENSION','content':'Making a living and attending to Nadia both matter.',
                                'cues':['nadia'],'enables':['WORK','CARE'],'scope':{'locations':['workshop'],'counterpart':'nadia'},
                                'tendencies':[{'action':'CARE','polarity':'APPROACH'},{'action':'WORK','polarity':'WITHHOLD'}]},'activity_refs':o['project_refs']}]}
                        if p['actor']['id']!='mother' or stage['phase']!='call':return {'task':task,'candidates':[]}""")
replace("if stage['phase']=='acquire':","if stage['phase'] in ('later_call','adult_later'):return {'task':task,'candidates':[]}\n                    if stage['phase']=='acquire':")
replace("w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.20","""w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.20
                    mother=next(q for q in people if q['id']=='mother')
                    mother['body']['rest']=.99
                    mother['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'},{'id':'care','object':'Nadia care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]""")
replace("stage['phase']='later';giver='father' if mode=='different_giver' else 'mother'","""stage['phase']='prior_work'
                    self.assertEqual(r.step('mother')['attempt'],'WORK')
                    stage['phase']='later';giver='father' if mode=='different_giver' else 'mother'""")
replace("self.assertEqual(r.step(giver,requested_action='CARE',target='nadia')['status'],'PERFORMED')","self.assertEqual(r.step(giver)['status'],'PERFORMED')")
replace("if p.get('actor',{}).get('id')=='nadia' and stage['phase']=='call':","if p.get('actor',{}).get('id')=='nadia' and stage['phase'] in ('call','later_call'):")
replace(";self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')","\n                            if stage['phase']=='call':self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')")
replace("if mode.startswith('responded') and p.get('actor',{}).get('id')=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'CARE'}","if mode.startswith('responded') and p.get('actor',{}).get('id')=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'WAIT' if stage['phase']=='later_call' else 'CARE'}")
replace("self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')","""self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
                        # Ordinary lapse of original cue; no synthetic sign insertion.
                        stage['phase']='quiet';r.background(3,[])
                        adult=r.ledger.actor('mother')[1];w=r.ledger.world()[1]
                        pre=compose(materialize(adult,w),actor_access(adult,w))
                        prior='work_care' in [f['id'] for f in pre.recruited]
                        self.assertEqual(prior,os.environ['R88_PRIOR']!='NONE')
                        old=[v['id'] for v in pre.recruited if stage.get('adult_basis') is not None and v.get('lived_affect',{}).get('basis')==stage['adult_basis']]
                        # A fresh actual call is settled independently as unfinished.
                        stage['phase']='later_call';x=r.step('nadia')
                        self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL'))
                        adult=r.ledger.actor('mother')[1];child=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                        before={'body':deepcopy(child['body']),'care_count':len(child.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()}
                        stage['phase']='adult_later';x=r.step('mother')
                        decision=stage['later_choice']
                        self.assertEqual(x['attempt'],'CARE' if decision['prior'] and decision['new'] and decision['care_options'] else 'WAIT')
                        child2=r.ledger.actor('nadia')[1];w2=r.ledger.world()[1]
                        after={'body':child2['body'],'care_count':len(child2.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w2,sort_keys=True).encode()).hexdigest()}
                        print('R88_PRIOR',json.dumps({'prior_arm':os.environ['R88_PRIOR'],'source':os.environ['R87_ADULT_SOURCE'],'prior_offer':stage['work_care_offer'],'old_recruited_after_delay':old,'prior_recruited_after_delay':prior,'later_choice':decision,'attempt':x['attempt'],'status':x['status'],'before':before,'after':after},sort_keys=True),flush=True)""")

ns={'__name__':'r87_derivative','os':os,'json':json,'hashlib':hashlib}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ns['ReceivedCareReconstitution'])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
