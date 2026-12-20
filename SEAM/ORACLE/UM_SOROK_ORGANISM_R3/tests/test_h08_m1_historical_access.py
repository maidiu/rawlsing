"""Actual access loss, retained acquired facility, qualified later reaccess.
The content is fictional and fallible; neither repetition nor visibility suffices.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.practical_powers import active_repair_technique
from um_sorok_organism.reflective_regulation import offer_private_rehearsals
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

CONTENT='The repair at the bench felt surprisingly absorbing.'

class HistoricalMemoryAccess(unittest.TestCase):
    def arm(self,path,mode):
        s={'stage':'quiet','offers':[],'private':[],'target':None}
        def callback(task,p):
            if task=='expression':
                self.assertNotIn(CONTENT,str(p))
                return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                if s['stage'] in ('repair','inspect'):
                    options=[o for o in p['practical_options']
                        if o['operation']==s['stage'].upper() and o['project_id'] is None
                        and o['world_request']['material_object_ref']==s['target']]
                    self.assertEqual(len(options),1)
                    return {'task':task,'practical_option_id':options[0]['option_id']}
                if s['stage']=='rehearse':
                    rows=p.get('private_rehearsal_options',[])
                    if rows:
                        self.assertEqual(len(rows),1)
                        self.assertEqual(rows[0]['remembered_content_hypothesis'],CONTENT)
                        return {'task':task,'action':'WAIT','private_rehearsal_id':rows[0]['rehearsal_id'],
                            'private_rehearsal_content':'I can leave room for a meal as well.'}
                if s['stage']=='trial':
                    trials=[o for o in p['possible_end_trials'] if o['operation']=='EAT']
                    if trials:
                        self.assertEqual(len(trials),1)
                        return {'task':task,'action':'EAT','possible_end_trial_id':trials[0]['trial_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                cs=[]
                if p['actor']['id']!='worker':return {'task':task,'candidates':[]}
                if s['stage']=='repair':
                    cs.extend(p['historically_possible_repair_techniques'])
                    if s['index']==1:
                        self.assertEqual(len(cs),1)
                        cs.append({'kind':'MEMORY','content':CONTENT,'cue_terms':['repair']})
                    if s['index']==2:
                        decreases=p.get('historically_possible_memory_access_decreases',[])
                        self.assertEqual(len(decreases),1)
                        cs.extend(decreases)
                if s['stage']=='inspect':
                    offers=deepcopy(p.get('historically_possible_memory_reaccess',[]));s['offers'].extend(offers)
                    self.assertNotIn(CONTENT,str(p))
                    if offers and mode in ('restore','forged'):
                        c=deepcopy(offers[0]);cs.append(c)
                        if mode=='forged':c['basis']['current_cue_ref']='invented'
                if s['stage']=='rehearse':
                    rec=p.get('actual_private_rehearsal_analyst_only')
                    if rec:
                        s['private'].append(rec)
                        cs.append({'kind':'NOTICE_PRIVATE_POSSIBLE_END','rehearsal_ref':rec['id'],
                                   'possible_object':'a little room for a meal','possible_means':['EAT']})
                return {'task':task,'candidates':cs}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(callback));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['sites']['home']['stock']=30
            a=adult('worker','Worker');a['projects']=[{'id':'repair_training','object':'maintain things','means':['REPAIR'],'status':'active','priority':.5},
                {'id':'ordinary_meal','object':'eat a meal','means':['EAT'],'status':'active','priority':.4}]
            rt.ledger.initialize(w,[a])
            src=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'worker',
                'location':'home','start_clock':0,'end_clock':7,'max_hours_per_active_day':3,'description':'bounded modeled component practice'})
            rt.background(7,processes=[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'worker','location':'home','source_ref':src['source_ref'],
                'hours_per_active_day':3,'provisional_exposure_fraction':1.,'operation':'REPAIR','mode':'SOLO_COMPONENT_PRACTICE'}])
            refs=[]
            for _ in range(3):
                rt.step('worker',requested_action='REST');old=set(rt.ledger.world()[1]['material_objects'])
                self.assertEqual(rt.step('worker',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                refs.append((set(rt.ledger.world()[1]['material_objects'])-old).pop())
            for i,ref in enumerate(refs):
                s['stage']='quiet';rt.step('worker',requested_action='REST');s.update(stage='repair',target=ref,index=i)
                self.assertEqual(rt.step('worker')['status'],'PERFORMED')
            a=rt.ledger.actor('worker')[1];m=deepcopy(a['memories'][0]);tech=deepcopy(active_repair_technique(a,'home'))
            self.assertIsNotNone(tech);self.assertEqual(m['status'],'ACTOR_INACCESSIBLE');self.assertEqual(m['content'],CONTENT)
            self.assertEqual(len(m['accessibility_transitions']),1)
            s['stage']='quiet';rt.step('worker',requested_action='REST');rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            # An actual quiet interval and visible formative object alone do not restore access.
            s['stage']='rehearse';self.assertEqual(rt.step('worker')['attempt'],'WAIT');self.assertEqual(s['private'],[])
            self.assertEqual(rt.ledger.actor('worker')[1]['memories'][0],m)
            s.update(stage='inspect',target=refs[0] if mode=='wrong_object' else refs[1])
            before=rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):rt.step('worker')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            result=rt.step('worker',requested_action='INSPECT',object_ref=refs[1]) if mode=='injected' else rt.step('worker')
            self.assertEqual((result['attempt'],result['status']),('INSPECT','PERFORMED'))
            self.assertEqual(len(s['offers']),int(mode not in ('wrong_object','injected')))
            s['stage']='quiet';rt.step('worker',requested_action='REST');rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            a=rt.ledger.actor('worker')[1];now=a['memories'][0];self.assertEqual(active_repair_technique(a,'home'),tech)
            if mode=='restore':
                self.assertEqual(now['status'],'ACTOR_ACCESSIBLE');self.assertEqual(now['memory_accessibility_state'],'ACCESSIBLE')
                self.assertEqual(now['accessibility_transitions'][0],m['accessibility_transitions'][0]);self.assertEqual(len(now['accessibility_transitions']),2)
                for k in ('id','origin','experience','content'):self.assertEqual(now[k],m[k])
                # Historical access warrant has a real later consumer, not just a status update.
                bad=deepcopy(a);ev=now['accessibility_transitions'][-1]['event_ref'];bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=ev]
                self.assertEqual(offer_private_rehearsals(bad,rt.ledger.world()[1]['clock'],'home',['WAIT','EAT']),[])
                bad=deepcopy(a);bad['memories'][0]['accessibility_transitions'][1]['basis']['loss_digest']='forged'
                self.assertEqual(offer_private_rehearsals(bad,rt.ledger.world()[1]['clock'],'home',['WAIT','EAT']),[])
            else:self.assertEqual(now,m)
            s['stage']='rehearse';rt.step('worker');self.assertEqual(len(s['private']),int(mode=='restore'))
            self.assertEqual(len(rt.snapshot('worker')['possible_ends']),int(mode=='restore'))
            # The new private possibility has an independently settled later actual trial.
            s['stage']='trial';food=rt.ledger.world()[1]['sites']['home']['food'];r=rt.step('worker')
            self.assertEqual(r['attempt'],'EAT' if mode=='restore' else 'WAIT')
            self.assertEqual(rt.ledger.world()[1]['sites']['home']['food'],food-int(mode=='restore'))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_reaccess_changes_later_private_and_material_activity(self):
        for mode in ('restore','abstain','wrong_object','injected'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
    def test_forged_source_rejects_entire_current_transition(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db','forged')

if __name__=='__main__':unittest.main()
