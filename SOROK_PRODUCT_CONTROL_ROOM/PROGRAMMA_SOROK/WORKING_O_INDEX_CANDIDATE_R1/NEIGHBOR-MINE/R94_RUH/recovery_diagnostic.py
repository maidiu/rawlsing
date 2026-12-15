"""R90 wider native material and independent Other continuation of exact H520/H13.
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

# R90: keep the original actual work/care and independently received call,
# but widen the choice to actual paid activity, care, rest and a separate
# participant's work and institutional contribution. Experimental histories choose
# formation content; final selection reads only actual packet.
replace("if task=='actor_attempt':","""if task=='actor_attempt':
                        if stage['phase']=='other_work' and p['actor']['id']=='father':
                            rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='WORK' and q.get('project_id')=='work']
                            self.assertTrue(rows)
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        if stage['phase']=='other_petition' and p['actor']['id'] in ('neighbor','father'):
                            self.assertIn('SIGN_HALL_PETITION',[q['action'] for q in p.get('options',[])])
                            return {'task':task,'action':'SIGN_HALL_PETITION'}
                        if stage['phase']=='extra_work' and p['actor']['id']=='mother':
                            rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='WORK' and q.get('project_id')=='work']
                            if not rows:return {'task':task,'action':'WAIT'}
                            return {'task':task,'practical_option_id':rows[0]['option_id']}""")
replace("'action':'WORK','polarity':'WITHHOLD'","'action':'WORK','polarity':os.environ['R90_WORK_POLARITY']")
replace("'affect_name':'particular solicitation','personal_sense':'This actual encounter acquires significance for my participation.','course_orientation':'APPROACH'","'affect_name':'particular solicitation','personal_sense':'This actual encounter acquires significance for my participation.','course_orientation':os.environ['R90_CHILD_SIGN']")
replace("stage['later_choice']={'prior':prior,'new':[(f['id'],f['lived_affect']['course_orientation']) for f in new],'care_options':len(rows)}\n                                if not (prior and any(f['lived_affect']['course_orientation']=='APPROACH' for f in new)):\n                                    return {'task':task,'action':'WAIT'}","""work=[q for q in p.get('practical_options',[]) if q.get('operation')=='WORK' and q.get('project_id')=='work']
                                tendencies=[t['polarity'] for f in forms if f['id']=='work_care' for t in f.get('tendencies',[]) if t.get('action')=='WORK']
                                approach=any(f['lived_affect']['course_orientation']=='APPROACH' for f in new)
                                rest=p['actor']['body']['rest']
                                # Controlled semantic policy, not a native universal priority.
                                # The actual available field and historically acquired orientation
                                # can change a later activity. The arm label is never read here.
                                chosen='WAIT'
                                if rest<.42 and 'REST' in [q['action'] for q in p.get('options',[])]:chosen='REST'
                                elif prior and 'APPROACH' in tendencies and work:chosen='WORK'
                                elif prior and approach and rows:chosen='CARE'
                                stage['later_choice']={'prior':prior,'new':[(f['id'],f['lived_affect']['course_orientation']) for f in new],
                                    'care_options':len(rows),'work_options':len(work),'work_tendencies':tendencies,'rest':rest,'chosen':chosen}
                                if chosen=='WORK':return {'task':task,'practical_option_id':work[0]['option_id']}
                                if chosen in ('WAIT','REST'):return {'task':task,'action':chosen}""")
replace("stage['phase']='quiet';r.background(3,[])","""stage['phase']='quiet';r.background(3,[])
                        # These are independently elected actual Other activities, not
                        # child/parent scripted consequences. Additional workload, when
                        # exercised, precedes the new call and changes the material history.
                        other_before=deepcopy(r.ledger.world()[1]['accounts'])
                        stage['phase']='other_work';other=r.step('father')
                        self.assertEqual((other['attempt'],other['status']),('WORK','PERFORMED'))
                        stage['phase']='other_petition';petition=r.step('neighbor')
                        self.assertEqual((petition['attempt'],petition['status']),('SIGN_HALL_PETITION','PERFORMED'))
                        board=r.ledger.world()[1]['institutions']['hall_board']
                        self.assertEqual(len(board['hall_petition_signatures']),1)
                        second=r.step('father')
                        self.assertEqual((second['attempt'],second['status']),('SIGN_HALL_PETITION','PERFORMED'))
                        institutional=r.ledger.world()[1]
                        self.assertEqual(institutional['sites']['hall']['access'],'public')
                        self.assertEqual({q['actor'] for q in institutional['institutions']['hall_board']['hall_petition_signatures']},{'father','neighbor'})
                        stage['extra_attempts']=[]
                        for _ in range(int(os.environ['R90_EXTRA_WORK'])):
                            stage['phase']='extra_work';xx=r.step('mother')
                            stage['extra_attempts'].append((xx['attempt'],xx['status']))
                            if xx['attempt']!='WORK' or xx['status']!='PERFORMED':break
                        stage['other_history']={'father_attempt':other['attempt'],'father_status':other['status'],'neighbor_attempt':petition['attempt'],'neighbor_status':petition['status'],'father_petition':second['attempt'],'hall_access':institutional['sites']['hall']['access'],'rule_receipt':institutional['institutions']['hall_board']['rule_history'][-1],'accounts_before':other_before,'accounts_after':r.ledger.world()[1]['accounts']}""")
replace("self.assertEqual(x['attempt'],'CARE' if decision['prior'] and decision['new'] and decision['care_options'] else 'WAIT')","""self.assertEqual(x['attempt'],decision['chosen'])
                        self.assertEqual(x['status'],'PERFORMED')""")
replace("before={'body':deepcopy(child['body']),'care_count':len(child.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()}","""before={'body':deepcopy(child['body']),'mother_body':deepcopy(adult['body']),'accounts':deepcopy(w['accounts']),'care_count':len(child.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()}""")
replace("after={'body':child2['body'],'care_count':len(child2.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w2,sort_keys=True).encode()).hexdigest()}","""after={'body':child2['body'],'mother_body':r.ledger.actor('mother')[1]['body'],'accounts':w2['accounts'],'care_count':len(child2.get('experienced_care_events',[])),'world_digest':hashlib.sha256(json.dumps(w2,sort_keys=True).encode()).hexdigest()}
                        if x['attempt']=='WORK':
                            self.assertGreater(after['accounts']['mother'],before['accounts']['mother'])
                            self.assertEqual(after['care_count'],before['care_count'])
                        if x['attempt']=='CARE':
                            self.assertGreater(after['care_count'],before['care_count'])
                            self.assertGreater(after['body']['comfort'],before['body']['comfort'])
                        if x['attempt']=='REST':
                            self.assertGreater(after['mother_body']['rest'],before['mother_body']['rest'])
                        self.assertGreater(stage['other_history']['accounts_after']['father'],stage['other_history']['accounts_before']['father'])
                        print('R90_WHOLE_LIFE',json.dumps({'work_polarity':os.environ['R90_WORK_POLARITY'],'sign':os.environ['R90_CHILD_SIGN'],'extra_work':os.environ['R90_EXTRA_WORK'],'prior_arm':os.environ['R88_PRIOR'],'source':os.environ['R87_ADULT_SOURCE'],'others':stage['other_history'],'extra_attempts':stage['extra_attempts'],'choice':decision,'attempt':x['attempt'],'status':x['status'],'before':before,'after':after},sort_keys=True),flush=True)""")


# R94: actual recovery through R90 REST, renewed own child activity, re-election.
# No new actor form, world permission, or injected bodily recovery.
anchor=next(line for line in s.splitlines() if "print('R90_WHOLE_LIFE'" in line)
replace(anchor,anchor+"""
                        self.assertEqual(x['attempt'],'REST')
                        stage['phase']='later_call';renewal=r.step('nadia')
                        self.assertEqual((renewal['attempt'],renewal['status']),('SIGNAL','PARTIAL'))
                        aa=r.ledger.actor('mother')[1];cc=r.ledger.actor('nadia')[1];ww=r.ledger.world()[1]
                        pre94={'mother_body':deepcopy(aa['body']),'child_body':deepcopy(cc['body']),'care_count':len(cc.get('experienced_care_events',[])),'accounts':deepcopy(ww['accounts']),'world_digest':hashlib.sha256(json.dumps(ww,sort_keys=True).encode()).hexdigest()}
                        stage['phase']='adult_later';later=r.step('mother');choice94=deepcopy(stage['later_choice'])
                        self.assertEqual(later['attempt'],choice94['chosen']);self.assertEqual(later['status'],'PERFORMED')
                        aa=r.ledger.actor('mother')[1];cc=r.ledger.actor('nadia')[1];ww=r.ledger.world()[1]
                        post94={'mother_body':deepcopy(aa['body']),'child_body':deepcopy(cc['body']),'care_count':len(cc.get('experienced_care_events',[])),'accounts':deepcopy(ww['accounts']),'world_digest':hashlib.sha256(json.dumps(ww,sort_keys=True).encode()).hexdigest()}
                        if later['attempt']=='CARE':self.assertGreater(post94['child_body']['comfort'],pre94['child_body']['comfort']);self.assertGreater(post94['care_count'],pre94['care_count'])
                        if later['attempt']=='WORK':self.assertGreater(post94['accounts']['mother'],pre94['accounts']['mother']);self.assertEqual(post94['care_count'],pre94['care_count'])
                        if later['attempt']=='REST':self.assertGreater(post94['mother_body']['rest'],pre94['mother_body']['rest'])
                        self.assertTrue(r.verify()['valid'])
                        print('R94_AFTER_REST',json.dumps({'prior':os.environ['R88_PRIOR'],'source':os.environ['R87_ADULT_SOURCE'],'work_polarity':os.environ['R90_WORK_POLARITY'],'sign':os.environ['R90_CHILD_SIGN'],'extra_work':os.environ['R90_EXTRA_WORK'],'before':pre94,'after':post94,'choice':choice94,'attempt':later['attempt'],'status':later['status']},sort_keys=True),flush=True)""")

ns={'__name__':'r87_derivative','os':os,'json':json,'hashlib':hashlib}
exec(compile(s,str(p),'exec'),ns)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ns['ReceivedCareReconstitution'])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
