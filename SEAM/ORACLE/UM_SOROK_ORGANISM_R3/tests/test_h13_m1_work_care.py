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

    def recurrent_arm(self,path,mode):
        state={'op':'WORK','cycle':0,'offers':[],'obstruction_offers':[]}
        obstruct=mode.startswith('obstruction_')
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if p['actor']['id']!='mother':
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='actor_attempt':
                op=state['op'];pid={'WORK':'work','CARE':'care'}.get(op)
                if not pid:return {'task':task,'action':'WAIT'}
                options=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid
                         and q['world_request'].get('addressed_party_ref')==(None if op=='WORK' else 'nadia')]
                self.assertTrue(options)
                return {'task':task,'practical_option_id':options[0]['option_id']}
            if task!='development':raise AssertionError(task)
            offers=p.get('historically_possible_recurrent_work_care_concerns',[])
            if state.get('reopening'):
                rows=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[])
                      if q['basis']['situated_relation_witness'].get('kind')=='REOPENED_WORK_CARE_COURSE']
                q,=rows
                self.assertNotIn('material_claim_digest',q['basis']['objective_work_reopening'])
                if mode=='obstruction_reopening_decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'REVALUE_RELATION',
                    'relation_id':q['basis']['relation_ref'],'reconstitution_basis_ref':q['basis_ref'],
                    'new_relation':'SUPPORTS'}]}
            if state.get('obstruction'):
                rows=p.get('historically_possible_work_care_obstructions',[])
                state['obstruction_offers'].append(copy(rows))
                self.assertNotIn('settlement_kind',str(p.get('actor_forms',{})))
                self.assertNotIn('obstruction_digest',str(rows))
                if mode=='obstruction_injected':
                    self.assertFalse(rows);return {'task':task,'candidates':[]}
                q,=rows
                if mode=='obstruction_decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'work_care_obstruction_basis_ref':'invented' if mode=='obstruction_forge' else q['id'],
                    'form':{'id':'interrupted-livelihood','kind':'MEDIATOR',
                            'content':'The work I rely on is not always there; I can no longer take that arrangement for granted.',
                            'cues':['attempt_not_completed'],'enables':[],
                            'scope':{'locations':['workshop']}},
                    'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[q['current_sign_ref']],
                            'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[q['target_form_ref']],
                            'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
                    'source_links':[{'source_form_ref':q['target_form_ref'],'relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]}
            if state['op']!='CARE':return {'task':task,'candidates':[]}
            state['offers'].append(copy(offers))
            if state['cycle']<2 or mode in ('abstain','interrupted'):
                return {'task':task,'candidates':[]}
            q,=offers
            self.assertEqual(len(q['courses']),3)
            self.assertEqual(len(set(q['prior_episode_refs'])),5)
            self.assertNotIn('participation_digest',str(q))
            prior=q['prior_episode_refs'] if mode!='cut_prior' else q['prior_episode_refs'][2:]
            return {'task':task,'candidates':[{'kind':'ADD_FORM',
                'work_care_basis_ref':'invented' if mode=='forge' else q['id'],
                'formation_basis':{'experience_ref':p['experience']['ref'],
                    'cue_refs':[q['care_sign_ref'],q['recipient_presence_ref']],
                    'prior_episode_refs':prior,'source_form_refs':[],
                    'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
                'activity_refs':q['project_refs'],
                'form':{'id':'recurrent-work-care','kind':'TENSION',
                    'content':'Making a living and being there for Nadia recur together, but neither settles the other.',
                    'cues':['nadia'],'enables':['WORK','CARE'],
                    'scope':{'locations':['workshop'],'counterpart':'nadia'},
                    'tendencies':[{'action':'WORK','polarity':'APPROACH'},
                                  {'action':'WORK','polarity':'WITHHOLD'},
                                  {'action':'CARE','polarity':'APPROACH'}]}}]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=0. if mode=='unpaid' else 100.
            a=adult('mother','Mother','workshop');a['body']['rest']=.99
            a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'},
                          {'id':'care','object':'Nadia care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.1
            actors=[a,n]
            if obstruct:actors.append(adult('father','Father','workshop'))
            rt.ledger.initialize(w,actors)
            for j in range(3):
                state.update(cycle=j,op='REST')
                for _ in range(3):rt.step('mother',requested_action='REST')
                state['op']='WORK'
                q=rt.step('mother',requested_action='WORK') if j==1 and mode=='interrupted' else rt.step('mother')
                self.assertEqual((q['attempt'],q['status']),('WORK','PERFORMED'))
                state['op']='CARE'
                if j==2 and mode in ('forge','cut_prior'):
                    before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                    with self.assertRaises(InvalidDevelopment):rt.step('mother')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                    return
                q=rt.step('mother');self.assertEqual((q['attempt'],q['status']),('CARE','PERFORMED'))
            self.assertEqual([bool(q) for q in state['offers']],[False,False,mode!='interrupted'])
            a=rt.ledger.actor('mother')[1]
            self.assertEqual('recurrent-work-care' in a['forms'],mode in ('admit','unpaid') or obstruct)
            if mode in ('admit','unpaid') or obstruct:
                from um_sorok_organism.historical_formation import historical_form_standing
                f=a['forms']['recurrent-work-care'];b=f['historical_formation']['work_care_basis']
                self.assertTrue(historical_form_standing(a,f))
                rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                s=compose(materialize(a,world),actor_access(a,world))
                self.assertIn(f['id'],{q['id'] for q in s.recruited})
                self.assertTrue(any(q.get('action')=='WORK' for q in s.antagonisms))
                from um_sorok_organism.historical_work_care import qualified_recurrent_work_care_refs
                self.assertIn(b['id'],qualified_recurrent_work_care_refs(world,a))
                for settlement in b['objective_settlements']['settlements']:
                    self.assertEqual(settlement['settlement_kind'],'UNPAID' if mode=='unpaid' else 'PAID')
                    bad=copy(world);claim=bad['material_claims'][settlement['material_claim_ref']-1]
                    claim['controller']='different_controller'
                    self.assertNotIn(b['id'],qualified_recurrent_work_care_refs(bad,a))
                    self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,bad),actor_access(a,bad)).recruited})
                for pair in b['recurrent_work_care_courses']:
                    for key in ('work','care'):
                        q=pair[key];cut=copy(a)
                        cut['participation_history']=[p for p in cut['participation_history'] if p.get('event_ref')!=q['event_ref']]
                        self.assertFalse(historical_form_standing(cut,f))
                absent=copy(world);absent['positions']['nadia']='home'
                self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,absent),actor_access(a,absent)).recruited})
            if obstruct:
                # Native H264 institution introduction, after actual paid
                # work. No new employer motivation or actor belief asserted.
                from tests.test_labor_dependency_r19 import employment_spec
                notice=rt.register_sourcefree_work_regime(employment_spec())['terms_notice_ref']
                state['op']='REST'
                self.assertEqual(rt.step('mother',requested_action='REST')['status'],'PERFORMED')
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                state.update(op='WORK',obstruction=True)
                before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
                if mode=='obstruction_forge':
                    with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORK_CARE_OBSTRUCTION'):rt.step('mother')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                    return
                q=rt.step('mother',requested_action='WORK') if mode=='obstruction_injected' else rt.step('mother')
                self.assertEqual((q['attempt'],q['status']),('WORK','BLOCKED'))
                state['obstruction']=False
                a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                self.assertEqual(world['accounts']['mother'],before[0][1]['accounts']['mother'])
                formed=mode in ('obstruction_admit','obstruction_reopening','obstruction_reopening_decline')
                self.assertEqual('interrupted-livelihood' in a['forms'],formed)
                self.assertEqual(bool(state['obstruction_offers'][-1]),mode!='obstruction_injected')
                if formed:
                    f=a['forms']['interrupted-livelihood'];b=f['historical_formation']['work_care_obstruction_basis']
                    self.assertTrue(historical_form_standing(materialize(a,world),f))
                    sit=compose(materialize(a,world),actor_access(a,world))
                    self.assertIn(f['id'],{q['id'] for q in sit.recruited})
                    self.assertNotIn('recurrent-work-care',{q['id'] for q in sit.recruited})
                    # Earlier concern remains historically intact despite
                    # current inhibition. Cut the new independent source.
                    cut=copy(world);cut['work_regimes']['workshop']['work_obstructions']=[]
                    self.assertFalse(historical_form_standing(materialize(a,cut),f))
                    self.assertTrue(historical_form_standing(materialize(a,cut),a['forms']['recurrent-work-care']))
                    local=copy(a);local['labor_dependency_encounters']=[]
                    self.assertFalse(historical_form_standing(materialize(local,world),f))
                    rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                    a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                    self.assertTrue(historical_form_standing(materialize(a,world),f))
                    if mode.startswith('obstruction_reopening'):
                        state['op']='REST'
                        self.assertEqual(rt.step('mother',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                        # The relation remains as it was after permission
                        # alone; actual resumed participation is necessary.
                        a=rt.ledger.actor('mother')[1]
                        link,=[q for q in a['links'] if q.get('source')==f['id']]
                        self.assertEqual(link['relation'],'INHIBITS')
                        state.update(op='WORK',reopening=True)
                        q=rt.step('mother');self.assertEqual((q['attempt'],q['status']),('WORK','PERFORMED'))
                        state['reopening']=False
                        a=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
                        link,=[q for q in a['links'] if q.get('source')==f['id']]
                        revised=mode=='obstruction_reopening'
                        self.assertEqual(link['relation'],'SUPPORTS' if revised else 'INHIBITS')
                        from um_sorok_organism.historical_work_care import qualified_recurrent_work_care_refs
                        if revised:
                            rev=link['relational_history'][-1]['reconstitutive_revision']
                            self.assertIn(rev['basis_ref'],qualified_recurrent_work_care_refs(world,a))
                            cut=copy(world);idx=rev['basis']['objective_work_reopening']['material_claim_ref']-1
                            cut['material_claims'][idx]['goods_produced']+=1
                            self.assertNotIn(rev['basis_ref'],qualified_recurrent_work_care_refs(cut,a))
                            projected=[q for q in materialize(a,cut).links if q['id']==link['id']]
                            self.assertEqual(projected[0]['relation'],'INHIBITS')
                            self.assertTrue(historical_form_standing(materialize(a,cut),f))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_recurrent_work_care_acquisition_and_refusal(self):
        for mode in ('admit','unpaid','abstain','interrupted','forge','cut_prior'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db',mode)

    def test_actual_changed_work_condition_reconstitutes_care_concern(self):
        for mode in ('obstruction_admit','obstruction_decline','obstruction_injected','obstruction_forge',
                     'obstruction_reopening','obstruction_reopening_decline'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.recurrent_arm(Path(d)/'life.db',mode)

    def interrupted_relief_arm(self,path,mode,direction_mode=None):
        state={'op':'WORK','cycle':0,'offers':[],'direction_offers':0,'trials':0,'takeups':0,
               'elect_relief':False,'object':None,'semantic_form_views':0}
        relief_mode=mode in ('relief','relief_decline','relief_injected','relief_empty','relief_ordinary','relief_forge')
        obstructed=mode in ('blocked','blocked_decline','blocked_forge','blocked_injected') or relief_mode
        def policy(task,p):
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
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if p['actor']['id']!='mother':
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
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
                if not pid:return {'task':task,'action':'WAIT'}
                options=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid
                         and q['world_request'].get('addressed_party_ref')==(None if op=='WORK' else 'nadia')]
                self.assertTrue(options)
                return {'task':task,'practical_option_id':options[0]['option_id']}
            if task!='development':raise AssertionError(task)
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
                w['sites']['workshop']['material_use_grants']=['mother','father']
                w['holdings']={'mother':{'food':30},'father':{'food':20},'nadia':{'food':20}}
                a['projects'].append({'id':'repair_training','object':'ordinary maintenance',
                                       'means':['REPAIR'],'status':'active'})
            rt.ledger.initialize(w,[a,n,*peers])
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
                    state.update(op='DRAW_WAGE_RELIEF',elect_relief=bool(direction_mode and direction_mode!='no_election'))
                    self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                    aa=rt.ledger.actor('mother')[1];ww=rt.ledger.world()[1]
                    self.assertEqual(aa['forms'][f['id']]['historical_formation']['work_care_basis'],b)
                    self.assertIn(b['id'],qualified_recurrent_work_care_refs(ww,aa))
                    self.assertGreater(state['semantic_form_views'],0)
                    self.assertIn('objective_settlements',aa['forms']['recurrent-work-care']['historical_formation']['work_care_basis'])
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

    def test_recurrent_work_care_with_actual_institutional_interruption(self):
        for mode in ('blocked','blocked_decline','blocked_forge','blocked_injected'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.interrupted_relief_arm(Path(d)/'life.db',mode)

    def test_recurrent_work_care_with_actual_alternative_relief(self):
        for mode in ('relief','relief_decline','relief_injected','relief_empty','relief_ordinary','relief_forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.interrupted_relief_arm(Path(d)/'life.db',mode)

    def test_relief_related_power_may_participate_in_independent_new_direction(self):
        for mode in ('admit','decline','no_election','no_facility','no_trial','no_takeup','forge'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.interrupted_relief_arm(Path(d)/'life.db','relief',direction_mode=mode)
