"""H02 joined actual-life sourcefree court: novel expressive means.

No seeded developmental records; reuse the real early-life protocol, then
branch matched committed history before optional semantic construction.
"""
import tempfile
import unittest
import shutil
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world, copy
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_symbolic_means import performed_episode


class SymbolicMeans(unittest.TestCase):
    def test_new_symbolic_use_without_original_responder(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            stage={'action':'SIGNAL','other':None,'reply':'SPEAK','formation':None}
            seen=[]
            def policy(task,p):
                aid=p['actor']['id'] if 'actor' in p else None
                if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                if task=='development':
                    proposals=(p.get('historically_possible_social_vocal_development',[])
                               +p.get('historically_possible_cultural_references',[]))
                    if aid=='nadia' and stage['formation']:
                        rows=p.get('historically_qualified_symbolic_means_sources',[])
                        if rows:
                            seen.append(copy(rows))
                            if stage['formation']!='none':
                                b=rows[-1]; ex=p['experience']
                                text=('Keeping this shape in the company of others has become an inviting practice.'
                                      if stage['formation']!='different' else
                                      'Letting the familiar shape draw someone new into looking together.')
                                proposals.append({'kind':'ADD_FORM','form':{'id':'showing_shape',
                                    'kind':'MEDIATOR','content':text,'cues':['object_present'],
                                    'enables':['SPEAK'],'scope':{'locations':['home']}},
                                    'formation_basis':{'experience_ref':ex['ref'],
                                         'cue_refs':[b['formation_sign_ref']], 'prior_episode_refs':[],
                                         'source_form_refs':[]},
                                    'new_undertaking':{'id':'showing_end','object':'sharing the familiar shape',
                                         'motive':text,'means':['SPEAK'],
                                         'symbolic_means_basis_ref':b['id'] if stage['formation']!='forged' else 'not_received'}})
                                # The actual inspection includes this material-object tag;
                                # the same particular object must be present again at use.
                                sign=next(c for c in ex['perceived_cues'] if c['id']==b['formation_sign_ref'])
                                self.assertIn('material_object',sign['tags'])
                                proposals[-1]['form']['cues']=['material_object']
                    return {'task':task,'candidates':proposals}
                if task=='actor_attempt':
                    if aid!='nadia':
                        if aid=='visitor' and stage.get('visitor_inspect'):
                            rows=[o for o in p['practical_options'] if o.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                            if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':stage['reply'] if p.get('requesting_actor') else 'REST'}
                    action=stage['action']
                    if action=='LATER':
                        rows=[o for o in p['practical_options'] if o.get('project_id')=='showing_end' and o['operation']=='SPEAK']
                        if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if action=='INSPECT':
                        rows=[o for o in p['practical_options'] if o.get('grounds_status') in (
                            'UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE','ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE')]
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if action=='SIGNAL' and stage['other'] is not None:
                        rows=[o for o in p['practical_options'] if o.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION'
                              and o['world_request']['addressed_party_ref']==stage['other']]
                        self.assertEqual(len(rows),1)
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':action}
                raise AssertionError(task)
            def runtime(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
            def child(rt):return rt.snapshot('nadia')
            baseline=root/'baseline.db'
            rt=runtime(baseline)
            try:
                adults=[adult('father','Father'),adult('mother','Mother')]
                for a in adults:a['projects']=[{'id':'vocal:'+a['id'],'object':'ordinary vocal and care activity',
                    'means':['SPEAK','FEED'],'priority':.2,'cue_terms':['home'],'status':'active'}]
                rt.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),*adults,adult('visitor','Visitor','workshop')])
                rt.step('nadia')
                anchor=next(r['id'] for r in child(rt)['power_exercises'] if r.get('actor_selected_preproject_exercise'))
                w=rt.ledger.world()[1]
                source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia',
                    'location':'home','start_clock':w['clock'],'end_clock':w['clock']+180,
                    'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration',
                    'operation':'SIGNAL','preproject_exercise_ref':anchor})
                rt.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home',
                    'source_ref':source['source_ref'],'hours_per_active_day':1,'provisional_exposure_fraction':1.,
                    'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':anchor}])
                stage.update(other='father',reply='FEED'); self.assertEqual(rt.step('nadia')['coactor'],'FEED')
                stage['reply']='SPEAK'; rt.step('nadia');rt.background(14)
                stage['other']='mother';rt.step('nadia');rt.background(450-child(rt)['age_days'])
                for i in range(4):
                    stage.update(action='REST',other=None);rt.step('nadia');rt.step('father');rt.step('mother')
                    stage.update(action='SIGNAL',other='father' if i%2==0 else 'mother')
                    self.assertEqual(rt.step('nadia')['coactor'],'SPEAK');rt.background(14)
                self.assertEqual(child(rt)['body']['language'],.35)
                self.assertEqual(child(rt)['projects'],[])
                self.assertFalse(any(e['actor_felt_attempt']=='SPEAK' for e in child(rt)['lived_genesis_episodes']))
                self.assertEqual(rt.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                obj=next(iter(rt.ledger.world()[1]['material_objects']))
                self.assertEqual(rt.step('father',requested_action='SPEAK',object_ref=obj)['status'],'PERFORMED')
                stage.update(action='INSPECT',other=None);self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                self.assertEqual(len(child(rt)['cultural_reference_practices']),1)
                stage['action']='SING';self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                self.assertTrue(any(e['operation']=='SING' and e['attempt_status_analyst_receipt']=='PERFORMED'
                                    for e in child(rt)['power_exercises']))
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
            for mode in ('formed','none','forged','different'):
                with self.subTest(mode=mode):
                    db=root/(mode+'.db');shutil.copyfile(baseline,db)
                    stage.update(action='INSPECT',formation=mode,visitor_inspect=False)
                    rt=runtime(db)
                    try:
                        before=rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']
                        if mode=='forged':
                            with self.assertRaisesRegex(InvalidDevelopment,'H01_SYMBOLIC_MEANS_UNQUALIFIED_SOURCE'):
                                rt.step('nadia')
                            self.assertEqual(before,(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']));continue
                        self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                        self.assertTrue(seen)
                        if mode=='none':self.assertEqual(child(rt)['projects'],[])
                        else:
                            project=child(rt)['projects'][0];self.assertEqual(project['id'],'showing_end')
                            self.assertEqual(project['historical_undertaking_basis']['exercised_operations'],[])
                            self.assertEqual(project['symbolic_means_basis']['object_ref'],obj)
                        stage['formation']=None
                        # Independent material relocation, disclosed external research moves.
                        for person in ('father','mother'):
                            self.assertEqual(rt.step(person,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                        self.assertEqual(rt.step('visitor',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                        saved=child(rt);self.assertTrue(rt.verify()['valid'])
                    finally:rt.close()
                    rt=runtime(db)
                    try:
                        self.assertEqual(child(rt),saved)
                        world=rt.ledger.world()[1]
                        self.assertFalse(any(world['positions'][x]=='home' for x in ('father','mother')))
                        options=rt.situated('nadia')['candidate_actions']
                        self.assertEqual(any(o['action']=='SPEAK' for o in options),mode!='none')
                        if mode!='none':
                            # Read-only severance controls against the actual cold source,
                            # without fabricating or overwriting the committed biography.
                            for field in ('cultural_reference_practices','vocal_coordination_practices','power_exercises'):
                                severed=copy(rt.ledger.actor('nadia')[1]);severed[field]=[]
                                projected=compose(materialize(severed,world),actor_access(severed,world))
                                self.assertNotIn('showing_shape',{x['id'] for x in projected.recruited})
                                self.assertFalse(any(a.get('project_id')=='showing_end' for o in projected.candidate_actions
                                                     for a in o.get('practical_alternatives',[])))
                        stage['action']='LATER';result=rt.step('nadia')
                        self.assertEqual(result['attempt'],'WAIT' if mode=='none' else 'SPEAK')
                        if mode!='none':
                            world=rt.ledger.world()[1];cue=world['cues'][-1]
                            self.assertEqual(cue['material_object_ref'],obj)
                            self.assertTrue(cue['actual_spoken_object_demonstration'])
                            self.assertEqual(child(rt)['projects'][0]['operational_history'][-1]['operation'],'SPEAK')
                            self.assertEqual(len(rt.snapshot('visitor')['cultural_demonstrations']),1)
                            stage['visitor_inspect']=True
                            self.assertEqual(rt.step('visitor')['status'],'PERFORMED')
                            learned=rt.snapshot('visitor')['cultural_reference_practices']
                            self.assertEqual(len(learned),1);self.assertEqual(learned[0]['particular_speaker_ref'],'nadia')
                            self.assertEqual(learned[0]['object_ref'],obj)
                        else:self.assertFalse(rt.snapshot('visitor')['cultural_demonstrations'])
                        self.assertTrue(rt.verify()['valid'])
                    finally:rt.close()

    def test_attempt_not_independent_settlement(self):
        a={'id':'a','evidence_paths':[{'event':'e','experience_ref':'r','own_action':'SING'}],
           'participation_history':[{'actor':'a','event_ref':'e','experience_ref':'r',
               'own_attempted_operation':'SING','own_status':'PARTIAL'}]}
        episode={'event_ref':'e','experience_ref':'r','actor_felt_attempt':'SING','unfinished_own_activity':False}
        self.assertFalse(performed_episode(a,episode))
        a['participation_history'][0]['own_status']='PERFORMED'
        self.assertTrue(performed_episode(a,episode))

if __name__=='__main__':unittest.main()
