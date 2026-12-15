"""Actual work/care -> new concern -> focal nomination and later conduct."""
import tempfile,unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_work_care import work_care_standing

class WorkCareLife(unittest.TestCase):
    def arm(self,path,mode):
        state={'stage':'work','offers':[],'frames':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='actor_attempt':
                if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                stage=state['stage']
                if stage=='later':state['frames'].append(copy(p['situated']['attention_frame']))
                desired={'work':('WORK','work'),'care':('CARE','care'),'later':('WORK','work'),'care_again':('CARE','care')}.get(stage)
                if desired:
                    rows=[o for o in p['practical_options'] if (o['operation'],o.get('project_id'))==desired]
                    if stage=='care_again':rows=[o for o in rows if o.get('binding_status')=='QUALIFIED_AS_PRESENT' and o['world_request']['addressed_party_ref']=='nadia']
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                offers=p.get('historically_possible_work_care_concerns',[])
                if p['actor']['id']!='mother' or state['stage']!='care' or not offers:return {'task':task,'candidates':[]}
                self.assertEqual(len(offers),1);o=offers[0];state['offers'].append(copy(o))
                self.assertNotIn('episode_digest',o);self.assertNotIn('bodily_cost_rest_delta',str(o))
                if mode=='abstain':return {'task':task,'candidates':[]}
                tendencies=[{'action':'CARE','polarity':'APPROACH'},{'action':'WORK','polarity':'WITHHOLD'}]
                if mode=='ambivalent':tendencies.append({'action':'WORK','polarity':'APPROACH'})
                if mode=='sustain':tendencies[-1]['polarity']='APPROACH'
                c={'kind':'ADD_FORM','work_care_basis_ref':o['id'] if mode!='forged' else 'invented',
                    'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[o['care_sign_ref'],o['recipient_presence_ref']],
                        'prior_episode_refs':[o['work_episode_ref']],'source_form_refs':[]},
                    'form':{'id':'work_care','kind':'TENSION','content':'Making a living and attending to Nadia both matter.',
                        'cues':['nadia'],'enables':['WORK','CARE'],'scope':{'locations':['workshop'],'counterpart':'nadia'},
                        'tendencies':tendencies},'activity_refs':o['project_refs']}
                return {'task':task,'candidates':[c]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=100.
            a=adult('mother','Mother','workshop');a['body']['rest']=.99
            a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'},
                {'id':'care','object':'Nadia care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.1
            rt.ledger.initialize(w,[a,n,*[adult('a_other'+str(i),'Other','home') for i in range(9)]])
            r=rt.step('mother',requested_action='WORK') if mode=='injected' else rt.step('mother')
            self.assertEqual((r['attempt'],r['status']),('WORK','PERFORMED'))
            state['stage']='care';before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'WORK_CARE_UNQUALIFIED_SOURCE'):rt.step('mother')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            r=rt.step('mother');self.assertEqual((r['attempt'],r['status']),('CARE','PERFORMED'))
            self.assertEqual(len(state['offers']),int(mode!='injected'))
            formed=mode not in ('abstain','injected');stored=rt.ledger.actor('mother')[1]
            self.assertEqual('work_care' in stored['forms'],formed)
            # Objective care remains the same even when no new concern forms.
            state['stage']='quiet';rt.step('mother',requested_action='REST')
            for i in range(9):self.assertEqual(rt.step('a_other'+str(i),requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            world=rt.ledger.world()[1];actor=rt.ledger.actor('mother')[1]
            def read(a=actor,w=world):return compose(materialize(a,w),actor_access(a,w))
            sit=read();self.assertEqual('work_care' in {f['id'] for f in sit.recruited},formed)
            nominations=sit.attention_frame.get('work_care_attention_nominations',[])
            self.assertEqual(bool(nominations),formed)
            # Same crowded field, actual changed focal allocation. All cues
            # are still accessible; nomination is not an experienced notice.
            presence=next(c['id'] for c in actor_access(actor,world).cues if c.get('kind')=='coactor_present' and c.get('source_actor')=='nadia')
            self.assertEqual(presence in sit.attention_frame['focally_eligible_cue_refs'],formed)
            if formed:
                b=actor['forms']['work_care']['historical_formation']['work_care_basis'];self.assertTrue(work_care_standing(actor,b))
                e=actor_access(actor,world)
                for c in e.cues:c['tags']=[]
                self.assertIn('work_care',{f['id'] for f in compose(materialize(actor,world),e).recruited})
                self.assertTrue(any(x.get('kind')=='HISTORICALLY_RECRUITED_WORK_CARE_CONCERN' for x in sit.currents))
                self.assertIn(nominations[0]['cue_ref'],sit.attention_frame['focally_eligible_cue_refs'])
                self.assertLessEqual(len(sit.attention_frame['focally_eligible_cue_refs']),sit.attention_frame['focal_capacity_provisional'])
                self.assertTrue(sit.attention_frame['accessible_but_not_focally_selected_refs'])
                self.assertTrue(sit.attention_frame['nonselected_cues_not_conclusively_unnoticed'])
                for field in ('evidence_paths','participation_history','lived_genesis_episodes','care_contribution_episodes'):
                    bad=copy(actor);bad[field]=[];s=read(bad)
                    self.assertNotIn('work_care',{f['id'] for f in s.recruited});self.assertFalse(s.attention_frame.get('work_care_attention_nominations'))
                absent=copy(world);absent['positions']['nadia']='home';s=read(actor,absent)
                self.assertFalse(s.attention_frame.get('work_care_attention_nominations'));self.assertTrue(work_care_standing(actor,b))
                unrelated=copy(actor);unrelated['projects'].append({'id':'other_work','object':'another course','means':['WORK'],'status':'active'})
                self.assertNotIn('work_care',{f['id'] for f in read(unrelated).recruited})
                if mode=='ambivalent':self.assertTrue(any(x['action']=='WORK' for x in sit.antagonisms))
            state['stage']='later';money=world['accounts']['mother'];r=rt.step('mother')
            self.assertEqual(r['attempt'],'WAIT' if mode=='withhold' else 'WORK')
            self.assertEqual(rt.ledger.world()[1]['accounts']['mother']>money,mode!='withhold')
            state['stage']='quiet';rt.step('mother',requested_action='REST')
            state['stage']='care_again';r=rt.step('mother')
            self.assertEqual(r['attempt'],'CARE' if formed else 'WAIT')
            if formed:self.assertEqual((r['status'],rt.ledger.world()[1]['public_history'][-1]['target']),('PERFORMED','nadia'))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_independent_work_care_and_later_activity(self):
        for mode in ('withhold','ambivalent','sustain','abstain','injected'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
    def test_forged_basis_atomic(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db','forged')

    def recurrent_arm(self,path,mode,direction_mode=None,symbolic_mode=None,participation_mode=None):
        state={'op':'WORK','cycle':0,'offers':[],'direction_offers':0,'trials':0,'takeups':0,
               'elect_relief':False,'object':None,'semantic_form_views':0}
        relief_mode=mode in ('relief','relief_decline','relief_injected','relief_empty','relief_ordinary','relief_forge')
        obstructed=mode in ('blocked','blocked_decline','blocked_forge','blocked_injected') or relief_mode
        def policy(task,p):
            # Inspect actual model packets, not the native actor or the
            # world view. Local histories survive the packet projection.
            def check(x):
                if isinstance(x,dict):
                    if 'recurrent_work_care_courses' in x:
                        self.assertNotIn('objective_settlements',x)
                        self.assertTrue(x.get('id'))
                        state['semantic_form_views']+=1
                    if x.get('not_actor_accessible_account_or_current_work_permission') is True:
                        self.fail('objective settlement reached semantic constructor')
                    for v in x.values():check(v)
                elif isinstance(x,list):
                    for v in x:check(v)
            check(p)
            if task=='expression':
                if symbolic_mode and p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    return {'task':task,'speech':'Care is not simply something a wage earns.'}
                return {'task':task,'surface':'Ordinary activity.'}
            if p['actor']['id']!='mother':
                if symbolic_mode and p['actor']['id']=='father' and state['op']=='SYMBOLIC_ADDRESS' and task=='actor_attempt':
                    if symbolic_mode=='unaddressed':
                        return {'task':task,'action':'SPEAK','speech_intent':'Say a thought aloud.'}
                    q,=[o for o in p.get('addressed_lexical_options',[])
                         if o['world_request'].get('addressed_party_ref')=='mother' and o.get('project_id') is None]
                    return {'task':task,'practical_option_id':q['option_id'],'speech_intent':'Speak to Mother.'}
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='development' and state['op']=='SYMBOLIC_ADDRESS':
                e=p['experience'];offers=p.get('historically_possible_symbolic_recognitions',[])
                if symbolic_mode=='unaddressed':
                    self.assertFalse(offers);return {'task':task,'candidates':[]}
                q,=offers
                source,=[x for x in q['targets'] if x['form_ref']=='recurrent-work-care']
                self.assertEqual(source['target_formation_kind'],'RECURRENT_WORK_CARE')
                self.assertEqual(len(source['historical_constituents']['particular_courses']),3)
                self.assertNotIn('objective_settlements',str(source))
                self.assertNotIn('recurrent_configuration',source)
                if symbolic_mode=='decline' or state.get('renewed_address'):return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'particular-work-care-articulation','kind':'MEDIATOR','access':'articulated',
                    'content':'My experience of provision and care need not collapse into the wage.',
                    'cues':['speech'],'scope':{'locations':['workshop']},'enables':[]},
                    'source_links':[{'source_form_ref':'recurrent-work-care','relation':'RECRUITS','direction':'FROM_NEW_FORM'}],
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                        'prior_episode_refs':[source['origin_episode_ref']],
                        'source_form_refs':['recurrent-work-care'],'retain_current_receipt_witness':True,
                        'symbolic_recognition_basis_ref':'invented' if symbolic_mode=='forge' else q['id']}}]}
            if task=='actor_attempt':
                op=state['op'];pid={'WORK':'work','CARE':'care'}.get(op)
                if op=='DRAW_WAGE_RELIEF':
                    if state['elect_relief']:
                        rows=[(o,q) for o in p['practical_options'] if o['operation']==op
                              for q in o.get('historical_form_exercise_choices',[])
                              if q['source_form_ref']=='recurrent-work-care']
                        self.assertEqual(len(rows),1)
                        o,q=rows[0]
                        return {'task':task,'practical_option_id':o['option_id'],
                                'historical_form_exercise_ref':q['id']}
                    return {'task':task,'action':op}
                if op in ('TRAIN_REPAIR','DIRECTION_INSPECT','DIRECTION_REPAIR'):
                    action='INSPECT' if op=='DIRECTION_INSPECT' else 'REPAIR'
                    rows=[o for o in p['practical_options'] if o['operation']==action
                          and o.get('project_id') is None and o['world_request'].get('material_object_ref')==state['object']
                          and o.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    self.assertEqual(len(rows),1,(op,rows))
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if op=='DIRECTION_TRIAL':
                    rows=[q for q in p.get('possible_end_trials',[]) if q['operation']=='INSPECT'
                          and q.get('source_material_object_ref')==state['object']]
                    if rows:
                        self.assertEqual(len(rows),1);state['trials']+=1
                        return {'task':task,'action':'INSPECT','possible_end_trial_id':rows[0]['trial_id']}
                if op=='DIRECTION_FUTURE':
                    rows=[q for q in p['practical_options'] if q['operation']=='REPAIR'
                          and str(q.get('project_id','')).startswith('emergent_project_')]
                    if rows:
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                if op=='SYMBOLIC_RECEIVE':return {'task':task,'action':'REST'}
                if not pid:return {'task':task,'action':'WAIT'}
                options=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid
                         and q['world_request'].get('addressed_party_ref')==(None if op=='WORK' else 'nadia')]
                self.assertTrue(options)
                return {'task':task,'practical_option_id':options[0]['option_id']}
            if task!='development':raise AssertionError(task)
            if state['op']=='SYMBOLIC_RECEIVE':
                offers=[q for q in p.get('historically_possible_symbolic_participations',[])
                        if q.get('material_target_kind')=='RECURRENT_WORK_CARE']
                if participation_mode=='omit':
                    self.assertFalse(offers);return {'task':task,'candidates':[]}
                q,=offers
                self.assertEqual((q['mediator_ref'],q['target_ref'],q['source_operation'],q['receiving_operation']),
                                 ('particular-work-care-articulation','recurrent-work-care','DRAW_WAGE_RELIEF','REST'))
                if participation_mode=='decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'rest-after-shared-provision','kind':'TENSION',
                    'content':'Rest may also belong to this continuing life, rather than being purchased by exhaustion.',
                    'cues':['performed_rest'],'scope':{'locations':['workshop']},
                    'enables':['REST'],'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':q['current_sign_refs'],
                        'prior_episode_refs':[q['source_episode_ref']],
                        'source_form_refs':[q['mediator_ref'],q['target_ref']],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                        'symbolic_participation_basis_ref':'invented' if participation_mode=='forge' else q['id']}}]}
            if state['op']=='TRAIN_REPAIR':
                return {'task':task,'candidates':p.get('historically_possible_repair_techniques',[])}
            if state['op']=='DIRECTION_INSPECT':
                rows=[q for q in p.get('historically_possible_independent_directions',[])
                      if q['incidental_object_end_basis']['relation_kind']=='NEW_DIRECTION_AFTER_EXERCISED_ALTERNATIVE_PROVISION']
                state['direction_offers']+=len(rows)
                if not rows or direction_mode=='decline':return {'task':task,'candidates':[]}
                q,=rows;b=copy(q['incidental_object_end_basis'])
                self.assertNotIn('objective_settlements',b)
                self.assertNotIn('released_effort_hours',str(b))
                if direction_mode=='forge':b['relief_formation_ref']='invented'
                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                    'possible_object':'Restore a particular object for a new practical interest of my own.',
                    'possible_means':['INSPECT','REPAIR'],'cue_terms':['material_object'],
                    'origin_material_object_ref':q['world_material_object_ref'],
                    'perceived_cue_ref':q['source_cue_ref'],'incidental_object_end_basis':b}]}
            if state['op']=='DIRECTION_REPAIR':
                rows=[q for q in p.get('historically_possible_incidental_takeup',[]) if q.get('historical_direction_basis_ref')]
                state['takeups']+=len(rows)
                if rows and direction_mode!='no_takeup':
                    q,=rows
                    return {'task':task,'candidates':[{'kind':'TAKE_UP_POSSIBLE_END',
                        'possible_end_ref':q['possible_end_ref'],'later_perceived_cue_ref':q['later_perceived_cue_ref'],
                        'incidental_takeup_basis':q,'means':['REPAIR']}]}
            offers=p.get('historically_possible_recurrent_work_care_concerns',[])
            if state['op']!='CARE':return {'task':task,'candidates':[]}
            state['offers'].append(copy(offers))
            if state['cycle']<2 or mode in ('abstain','interrupted','blocked_injected'):
                return {'task':task,'candidates':[]}
            if relief_mode:
                richer=[q for q in offers if 'received_alternative' in q]
                self.assertEqual(len(richer),int(mode in ('relief','relief_decline','relief_ordinary','relief_forge')))
                if mode not in ('relief','relief_ordinary','relief_forge'):return {'task':task,'candidates':[]}
                richer_offer,=richer
                self.assertEqual(len(offers),2)
                self.assertEqual(richer_offer['received_alternative']['operation'],'DRAW_WAGE_RELIEF')
                self.assertNotIn('transfer_digest',str(richer_offer))
                q=next(x for x in offers if 'received_alternative' not in x) if mode=='relief_ordinary' else richer_offer
            else:q,=offers
            if obstructed:
                self.assertEqual([x.get('work_outcome') for x in q['courses']],
                                 [None,'OWN_ATTEMPT_UNFINISHED',None])
                self.assertNotIn('INSTITUTIONALLY_BLOCKED',str(q))
                self.assertNotIn('obstruction_ref',str(q))
                if mode=='blocked_decline':return {'task':task,'candidates':[]}
            self.assertEqual(len(q['courses']),3)
            self.assertEqual(len(set(q['prior_episode_refs'])),6 if mode in ('relief','relief_forge') else 5)
            self.assertNotIn('participation_digest',str(q))
            prior=q['prior_episode_refs'] if mode!='cut_prior' else q['prior_episode_refs'][2:]
            return {'task':task,'candidates':[{'kind':'ADD_FORM',
                'work_care_basis_ref':'invented' if mode in ('forge','blocked_forge','relief_forge') else q['id'],
                'formation_basis':{'experience_ref':p['experience']['ref'],
                    'cue_refs':[q['care_sign_ref'],q['recipient_presence_ref']],
                    'prior_episode_refs':prior,'source_form_refs':[],
                    'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
                'activity_refs':q['project_refs'],
                'form':{'id':'recurrent-work-care','kind':'TENSION',
                    'content':('Being there for Nadia need not depend only on my own wages; I have also turned to shared provision.'
                               if mode in ('relief','relief_forge') else
                               'Making a living and being there for Nadia recur together, but neither settles the other.'),
                    'cues':['nadia'],'enables':['WORK','CARE']+(['DRAW_WAGE_RELIEF'] if mode in ('relief','relief_forge') else []),
                    'scope':{'locations':['workshop'],'counterpart':'nadia'},
                    'tendencies':[{'action':'WORK','polarity':'APPROACH'},
                                  {'action':'WORK','polarity':'WITHHOLD'},
                                  {'action':'CARE','polarity':'APPROACH'}]+(
                                  [{'action':'DRAW_WAGE_RELIEF','polarity':'APPROACH'}] if mode in ('relief','relief_forge') else [])}}]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=0. if mode=='unpaid' else 100.
            a=adult('mother','Mother','workshop');a['body']['rest']=.99
            a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'},
                          {'id':'care','object':'Nadia care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.1
            peers=[adult('father','Father','workshop')] if obstructed else []
            if direction_mode:
                w['sites']['workshop']['stock']=80
                # Independently granted material use, never permission
                # inferred from the new concern or the repair facility.
                w['sites']['workshop']['material_use_grants']=['mother','father']
                w['holdings']={'mother':{'food':30},'father':{'food':20},'nadia':{'food':20}}
                a['projects'].append({'id':'repair_training','object':'ordinary maintenance',
                                       'means':['REPAIR'],'status':'active'})
            if symbolic_mode:
                father=peers[0]
                father['forms']['ordinary-speech']={'id':'ordinary-speech','actor':'father','kind':'PRACTICE',
                    'content':'Fictional incumbent speaking practice','enables':['SPEAK'],
                    'origin':['sourcefree-fictional-adult-fixture'],'cues':[],'always_recruitable':True,
                    'scope':{'locations':['workshop']},'access':'tacit','lifecycle':'ACTIVE','strength':.5}
            rt.ledger.initialize(w,[a,n,*peers])
            if symbolic_mode:
                rt.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY',
                    'source_ref':'fictional-work-care-articulation','paths':[
                    {'observer':x,'source_actor':y,'location':'workshop','from_clock':0,'through_clock':250,
                     'hearing':True,'sound_path':'audible','visual':True,'light':'lit',
                     'sightline':'unobstructed','facing':'source'} for x,y in [('mother','father'),('father','mother')]]})
            if direction_mode and direction_mode!='no_facility':
                src=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE',
                    'actor':'mother','location':'workshop','start_clock':0,'end_clock':7,
                    'max_hours_per_active_day':3,'description':'modeled ordinary material practice'})
                rt.background(7,processes=[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'mother',
                    'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':3,
                    'provisional_exposure_fraction':1.,'operation':'REPAIR','mode':'SOLO_COMPONENT_PRACTICE'}])
                for _ in range(2):
                    state['op']='REST'
                    rt.step('mother',requested_action='EAT')
                    rt.step('mother',requested_action='REST')
                    prior=set(rt.ledger.world()[1]['material_objects'])
                    self.assertEqual(rt.step('mother',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                    obj=(set(rt.ledger.world()[1]['material_objects'])-prior).pop()
                    rt.step('mother',requested_action='REST')
                    state.update(op='TRAIN_REPAIR',object=obj)
                    self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                from um_sorok_organism.practical_powers import active_repair_technique
                self.assertTrue(active_repair_technique(rt.ledger.actor('mother')[1],'workshop'))
            if obstructed:
                from tests.test_labor_dependency_r19 import employment_spec
                notice=rt.register_sourcefree_work_regime(employment_spec())['terms_notice_ref']
                for who in ('mother','father'):
                    self.assertEqual(rt.step(who,requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                    self.assertEqual(rt.step(who,requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                if relief_mode and mode!='relief_empty':
                    self.assertEqual(rt.step('father',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(rt.step('father',requested_action='CONTRIBUTE_WAGE_RELIEF')['status'],'PERFORMED')
            for j in range(3):
                state.update(cycle=j,op='REST')
                for _ in range(3):rt.step('mother',requested_action='REST')
                if direction_mode:rt.step('mother',requested_action='EAT')
                state['op']='WORK'
                if obstructed and j==1:
                    self.assertEqual(rt.step('father',requested_action='SUSPEND_WAGE_WORK',target='mother')['status'],'PERFORMED')
                q=rt.step('mother',requested_action='WORK') if j==1 and mode in ('interrupted','blocked_injected') else rt.step('mother')
                self.assertEqual((q['attempt'],q['status']),('WORK','BLOCKED' if obstructed and j==1 else 'PERFORMED'))
                if relief_mode and j==1:
                    state['op']='DRAW_WAGE_RELIEF'
                    rr=rt.step('mother',requested_action='DRAW_WAGE_RELIEF') if mode in ('relief_injected','relief_empty') else rt.step('mother')
                    self.assertEqual((rr['attempt'],rr['status']),('DRAW_WAGE_RELIEF','BLOCKED' if mode=='relief_empty' else 'PERFORMED'))
                state['op']='CARE'
                if j==2 and mode in ('forge','cut_prior','blocked_forge','relief_forge'):
                    before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                    with self.assertRaises(InvalidDevelopment):rt.step('mother')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                    return
                q=rt.step('mother');self.assertEqual((q['attempt'],q['status']),('CARE','PERFORMED'))
            self.assertEqual([bool(q) for q in state['offers']],[False,False,mode not in ('interrupted','blocked_injected')])
            a=rt.ledger.actor('mother')[1]
            self.assertEqual('recurrent-work-care' in a['forms'],mode in ('admit','unpaid','blocked','relief','relief_ordinary'))
            if mode in ('admit','unpaid','blocked','relief','relief_ordinary'):
                from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
                f=a['forms']['recurrent-work-care'];b=f['historical_formation']['work_care_basis']
                self.assertTrue(historical_form_standing(a,f))
                rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                s=compose(materialize(a,world),actor_access(a,world))
                self.assertIn(f['id'],{q['id'] for q in s.recruited})
                self.assertTrue(any(q.get('action')=='WORK' for q in s.antagonisms))
                from um_sorok_organism.historical_work_care import qualified_recurrent_work_care_refs
                self.assertIn(b['id'],qualified_recurrent_work_care_refs(world,a))
                self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),f))
                for j,settlement in enumerate(b['objective_settlements']['settlements']):
                    expected='INSTITUTIONALLY_BLOCKED' if obstructed and j==1 else 'UNPAID' if mode=='unpaid' else 'PAID'
                    self.assertEqual(settlement['settlement_kind'],expected)
                    bad=copy(world)
                    if expected=='INSTITUTIONALLY_BLOCKED':
                        self.assertNotIn('material_claim_ref',settlement)
                        bad['work_regimes']['workshop']['work_obstructions']=[]
                        cut=copy(a);cut['labor_dependency_encounters']=[]
                        self.assertFalse(historical_form_standing(cut,f))
                        self.assertIn(settlement['obstruction_ref'],s.readset)
                        self.assertIn(b['recurrent_work_care_courses'][j]['work']['unfinished_work_ref'],s.readset)
                    else:
                        bad['material_claims'][settlement['material_claim_ref']-1]['controller']='different_controller'
                    self.assertNotIn(b['id'],qualified_recurrent_work_care_refs(bad,a))
                    # The same local native history remains, but may not
                    # constitute another historical meaning via a severed world.
                    self.assertTrue(historical_form_standing(a,f))
                    self.assertFalse(historical_form_standing(world_qualified_formation_view(bad,a),f))
                    self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,bad),actor_access(a,bad)).recruited})
                if symbolic_mode:
                    state['op']='SYMBOLIC_ADDRESS'
                    before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                    if symbolic_mode=='forge':
                        with self.assertRaises(InvalidDevelopment):rt.step('father')
                        self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
                    self.assertEqual(rt.step('father')['status'],'PERFORMED')
                    a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                    fid='particular-work-care-articulation'
                    self.assertEqual(fid in a['forms'],symbolic_mode=='admit')
                    if symbolic_mode=='admit':
                        g=a['forms'][fid]
                        self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),g))
                        self.assertIn(fid,{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                        bad=copy(world)
                        bad['material_claims']=[q for q in bad['material_claims']
                            if not(q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW' and q.get('recipient')=='mother')]
                        self.assertTrue(historical_form_standing(a,g))
                        self.assertFalse(historical_form_standing(world_qualified_formation_view(bad,a),g))
                        self.assertNotIn(fid,{q['id'] for q in compose(materialize(a,bad),actor_access(a,bad)).recruited})
                    if not participation_mode:
                        self.assertTrue(rt.verify()['valid']);return
                if mode=='relief_ordinary':
                    self.assertNotIn('relief_source',b)
                    self.assertNotIn('DRAW_WAGE_RELIEF',f['enables'])
                if mode=='relief':
                    self.assertNotIn('DRAW_WAGE_RELIEF',{q['action'] for q in s.candidate_actions})
                    receipt=b['objective_settlements']['relief_transfer'];src=b['relief_source']
                    self.assertIn(receipt['transfer_ref'],s.readset)
                    cut=copy(world);cut['material_claims']=[q for q in cut['material_claims']
                        if not(q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW' and q.get('recipient')=='mother')]
                    self.assertNotIn(b['id'],qualified_recurrent_work_care_refs(cut,a))
                    cut=copy(a);cut['participation_history']=[q for q in cut['participation_history'] if q.get('event_ref')!=src['event_ref']]
                    self.assertFalse(historical_form_standing(cut,f))
                    # A fresh independently financed interruption and fresh
                    # transfer are needed for actual subsequent exercise.
                    state['op']='REST'
                    rt.step('father',requested_action='REST')
                    self.assertEqual(rt.step('father',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(rt.step('father',requested_action='CONTRIBUTE_WAGE_RELIEF')['status'],'PERFORMED')
                    self.assertEqual(rt.step('father',requested_action='SUSPEND_WAGE_WORK',target='mother')['status'],'PERFORMED')
                    aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                    ss=compose(materialize(aa,ww),actor_access(aa,ww))
                    self.assertIn(f['id'],next(q for q in ss.candidate_actions if q['action']=='DRAW_WAGE_RELIEF')['basis'])
                    if participation_mode:
                        # Renew the particular words after independent funding
                        # and suspension; no administrative settlement is speech.
                        state.update(op='SYMBOLIC_ADDRESS',renewed_address=True)
                        self.assertEqual(rt.step('father')['status'],'PERFORMED')
                    state.update(op='DRAW_WAGE_RELIEF',elect_relief=bool(
                        direction_mode and direction_mode!='no_election' or participation_mode and participation_mode!='omit'))
                    self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                    aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                    self.assertEqual(aa['forms'][f['id']]['historical_formation']['work_care_basis'],b)
                    self.assertIn(b['id'],qualified_recurrent_work_care_refs(ww,aa))
                    self.assertGreater(state['semantic_form_views'],0)
                    self.assertIn('objective_settlements',aa['forms']['recurrent-work-care']['historical_formation']['work_care_basis'])
                    if state['elect_relief']:
                        from um_sorok_organism.labor_dependency import qualified_elected_relief_transfer
                        event=ww['public_history'][-1]
                        clock=event['clock'];sign=event['primary_occurrence_cue_ref']
                        settled=qualified_elected_relief_transfer(ww,'mother','workshop',clock,sign)
                        self.assertIsNotNone(settled)
                        self.assertTrue(settled['financed_suspension_refs'])
                        self.assertEqual(len(settled['historically_settled_pool_prefix_refs']),4)
                        # Cutting the later independent service payment or
                        # funding must withhold this later exercise without
                        # erasing the earlier original relief constitution.
                        for kind in ('FINANCED_EMPLOYER_LABOR_SANCTION','ACTUAL_WAGE_FUNDED_RELIEF'):
                            bad=copy(ww)
                            bad['material_claims']=[q for q in bad['material_claims']
                                if not(q.get('kind')==kind and q['clock']>src['clock'])]
                            self.assertIn(b['id'],qualified_recurrent_work_care_refs(bad,aa))
                            self.assertIsNone(qualified_elected_relief_transfer(bad,'mother','workshop',clock,sign))
                    if participation_mode:
                        from um_sorok_organism.slow_recurrence import qualified_material_symbolic_participation_refs
                        latest=aa['evidence_paths'][-1]
                        self.assertTrue(latest.get('symbolic_course_edges_analytic_only'))
                        state.update(op='SYMBOLIC_RECEIVE',elect_relief=False)
                        if participation_mode=='forge':
                            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                            with self.assertRaises(InvalidDevelopment):rt.step('mother')
                            self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
                        q=rt.step('mother')
                        self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                        aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                        fid='rest-after-shared-provision'
                        self.assertEqual(fid in aa['forms'],participation_mode=='admit')
                        if participation_mode=='admit':
                            z=aa['forms'][fid];basis=z['historical_formation']['symbolic_participation_basis']
                            self.assertTrue(historical_form_standing(world_qualified_formation_view(ww,aa),z))
                            self.assertIn(basis['id'],qualified_material_symbolic_participation_refs(ww,aa))
                            # Sever only the later actual material draw. The
                            # earlier original work-care and articulation stand.
                            cut=copy(ww);later=latest['event']
                            when=next(e['clock'] for e in aa['lived_genesis_episodes'] if e['event_ref']==later)
                            claim=next(q for q in cut['material_claims'] if q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW'
                                       and q.get('recipient')=='mother' and q['clock']==when)
                            claim['amount']=0.
                            v=world_qualified_formation_view(cut,aa)
                            self.assertTrue(historical_form_standing(v,aa['forms']['recurrent-work-care']))
                            self.assertTrue(historical_form_standing(v,aa['forms']['particular-work-care-articulation']))
                            self.assertFalse(historical_form_standing(v,z))
                            self.assertNotIn(fid,{q['id'] for q in compose(materialize(aa,cut),actor_access(aa,cut)).recruited})
                            cut=copy(aa);next(p for p in cut['evidence_paths'] if p['event']==later).pop('symbolic_course_edges_analytic_only')
                            self.assertFalse(historical_form_standing(cut,z))
                            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                            aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                            self.assertTrue(historical_form_standing(world_qualified_formation_view(ww,aa),aa['forms'][fid]))
                        self.assertTrue(rt.verify()['valid']);return
                    if direction_mode:
                        from um_sorok_organism.historical_new_direction import qualified_relief_direction_refs
                        state.update(op='REST',elect_relief=False)
                        rt.step('mother',requested_action='REST')
                        rt.step('mother',requested_action='EAT')
                        prior=set(rt.ledger.world()[1]['material_objects'])
                        self.assertEqual(rt.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                        obj=(set(rt.ledger.world()[1]['material_objects'])-prior).pop()
                        state.update(op='DIRECTION_INSPECT',object=obj)
                        before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                        if direction_mode=='forge':
                            with self.assertRaises(ValueError):rt.step('mother')
                            self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                            return
                        self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                        offered=direction_mode not in ('no_election','no_facility')
                        formed=offered and direction_mode!='decline'
                        self.assertEqual(state['direction_offers'],int(offered))
                        self.assertEqual(len(rt.snapshot('mother')['possible_ends']),int(formed))
                        rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                        state['op']='DIRECTION_TRIAL' if direction_mode!='no_trial' else 'REST'
                        res=rt.step('mother')
                        tried=formed and direction_mode!='no_trial'
                        self.assertEqual(state['trials'],int(tried))
                        self.assertEqual(res['attempt'],'INSPECT' if tried else 'WAIT')
                        state['op']='REST';rt.step('mother',requested_action='REST')
                        state['op']='DIRECTION_REPAIR'
                        self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                        self.assertEqual(state['takeups'],int(tried))
                        taken=tried and direction_mode!='no_takeup'
                        aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                        projects=[p for p in aa['projects'] if p.get('possible_end_ref')]
                        self.assertEqual(len(projects),int(taken))
                        if taken:
                            pr,=projects;end,=aa['possible_ends'];basis=end['incidental_object_end_basis']
                            self.assertIn(basis['id'],qualified_relief_direction_refs(ww,aa))
                            def options(actor,world):
                                return [q for o in compose(materialize(actor,world),actor_access(actor,world)).candidate_actions
                                        for q in o.get('practical_alternatives',[]) if q.get('project_id')==pr['id']]
                            self.assertTrue(options(aa,ww))
                            cut=copy(aa);ev=basis['relief_use']['event_ref']
                            next(p for p in cut['evidence_paths'] if p['event']==ev).pop('pre_world_operative_policy_witness_analytic_only')
                            self.assertFalse(options(cut,ww))
                            # Cut only the second actual draw; the original
                            # relief-backed form remains historically valid.
                            cut=copy(ww);clock=basis['relief_exercise_clock']
                            claim=next(q for q in cut['material_claims'] if q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW'
                                       and q.get('recipient')=='mother' and q['clock']==clock)
                            claim['amount']=0.
                            self.assertIn(b['id'],qualified_recurrent_work_care_refs(cut,aa))
                            self.assertNotIn(basis['id'],qualified_relief_direction_refs(cut,aa))
                            self.assertFalse(options(aa,cut))
                            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                            state['op']='REST';rt.step('mother',requested_action='REST')
                            state['op']='DIRECTION_FUTURE'
                            before=rt.ledger.world()[1]['material_objects'][obj]['condition']
                            result=rt.step('mother');self.assertEqual((result['attempt'],result['status']),('REPAIR','PERFORMED'))
                            self.assertGreater(rt.ledger.world()[1]['material_objects'][obj]['condition'],before)
                            self.assertEqual(rt.ledger.world()[1]['material_objects'][obj]['owner'],'father')
                for pair in b['recurrent_work_care_courses']:
                    for key in ('work','care'):
                        q=pair[key];cut=copy(a)
                        cut['participation_history']=[p for p in cut['participation_history'] if p.get('event_ref')!=q['event_ref']]
                        self.assertFalse(historical_form_standing(cut,f))
                absent=copy(world);absent['positions']['nadia']='home'
                self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,absent),actor_access(a,absent)).recruited})
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_recurrent_work_care_acquisition_and_refusal(self):
        for mode in ('admit','unpaid','abstain','interrupted','forge','cut_prior'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db',mode)

    def test_recurrent_work_care_with_actual_institutional_interruption(self):
        for mode in ('blocked','blocked_decline','blocked_forge','blocked_injected'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db',mode)

    def test_recurrent_work_care_with_actual_alternative_relief(self):
        for mode in ('relief','relief_decline','relief_injected','relief_empty','relief_ordinary','relief_forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db',mode)

    def test_relief_related_power_may_participate_in_independent_new_direction(self):
        for mode in ('admit','decline','no_election','no_facility','no_trial','no_takeup','forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db','relief',direction_mode=mode)

    def test_symbolic_acquisition_from_particular_work_care_history(self):
        for mode in ('admit','decline','unaddressed','forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db','relief',symbolic_mode=mode)

    def test_symbolic_work_care_participation_requires_actual_later_draw_and_election(self):
        for mode in ('admit','decline','omit','forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db','relief',symbolic_mode='admit',participation_mode=mode)
