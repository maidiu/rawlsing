"""H198 detached successor of H196: performed recovery versus elapsed time.

Exact H196 prefix and shared-owner patches retained. Controlled callback,
not a claim of endogenous recuperation or a human physiological law.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from copy import deepcopy
from tests.test_h129_native_ordinary_material_sense import habitat
from tests.test_h179_compensated_cultural_contribution import paid_habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.organism import eligible
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,next_boundary
from um_sorok_organism.labor_dependency import SERVICE_WAGE_FORMAT_R3

class RecoveryAndCulturalLife(unittest.TestCase):
    def test_actual_recovery_then_second_service_and_later_recruitment(self):
        self.course(recover=True)

    def test_elapsed_time_without_recovery_preserves_missed_opportunity(self):
        self.course(recover=False)

    def course(self, *, recover):
        with TemporaryDirectory() as d:
            stage={'kind':'listen','notice':False,'takeup':False,'revalue':False};seen=[];sounds=[];alternatives=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                if task=='development':
                    if p['actor']['id']=='a' and stage['kind']=='listen':
                        rows=p.get('historically_possible_sound_discriminations',[])
                        if rows:
                            b=rows[0];sounds.append(deepcopy(b))
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','material_sound_basis':b,
                                'form':{'kind':'DISCRIMINATION','object':'acoustic quality','cues':[b['quality_ref']],
                                        'enables':['ORIENT'],'scope':{'locations':[b['location']]},'strength':.7}}]}
                    if stage['revalue']:
                        rows=p.get('historically_possible_compensated_project_revaluations',[])
                        if rows:
                            q=rows[0];b=q['compensated_course_revaluation_basis']
                            seen.append(q)
                            return {'task':task,'candidates':[{'kind':'REORGANIZE_PROJECT','project_id':q['project_id'],
                                'compensated_course_revaluation_basis':b,'priority':b['previous_priority']+.2,
                                'personal_significance':'This activity also contributes to my ordinary material life.'}]}
                    if stage['notice']:
                        rows=[q for q in p.get('historically_possible_ordinary_course_ends',[])
                              if q['source'].get('source_kind')=='PERSONALLY_LIVED_FREE_ACTIVITY']
                        if rows:
                            q=rows[0]
                            return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                                'possible_object':'Sing again','possible_means':['SING'],'cue_terms':['sing'],
                                'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                    if stage['takeup']:
                        rows=p.get('historically_possible_ordinary_course_takeups',[])
                        if rows:return {'task':task,'candidates':[rows[0]]}
                    return {'task':task,'candidates':[]}
                if task=='actor_attempt':
                    kind=stage['kind']
                    if p['actor']['id']=='a' and kind in ('listen','listen_formed'):
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION' and q.get('modality')=='auditory']
                        active=[q for q in p['situated']['currents'] if q.get('kind')=='DISCRIMINATION']
                        if kind=='listen_formed':
                            alternatives.append((deepcopy(active),deepcopy(p['practical_options'])))
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if rows and (kind=='listen' or active) else {'task':task,'action':'WAIT'}
                    if kind=='trial':
                        rows=[q for q in p['possible_end_trials'] if q.get('ordinary_course_basis_ref')]
                        return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
                    if kind in ('read','paid','project_free'):
                        rows=[q for q in p['practical_options'] if (
                            (kind=='read' and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION'
                                and q.get('operation')=='INSPECT' and q.get('occasion_notice_ref')=='song-notice')
                            or (kind=='paid' and q.get('grounds_status')=='ACTOR_LOCAL_COMPENSATED_PROJECT_COURSE')
                            or (kind=='project_free' and q.get('operation')=='SING' and q.get('project_id')
                                and q['world_request']['material_object_ref'] is None
                                and q['world_request']['addressed_party_ref'] is None))]
                        seen.extend(rows)
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                    return {'task':task,'action':{'free':'SING','accept':'ACCEPT_WORK_TERMS','withdraw':'WITHDRAW_FROM_WAGE_WORK','rest':'REST','wait':'WAIT'}[kind]}
                raise AssertionError(task)
            svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life'
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w,spec=paid_habitat(.5)
                spec['service_wage_statement_format']=SERVICE_WAGE_FORMAT_R3
                w['sites']['workshop']['ordinary_surfaces']=['table']
                o=deepcopy(habitat()['material_objects']['tile']);o['location']='workshop'
                o['ordinary_handling'].update(initial={'location':'workshop','surface':'table','face':0},
                    participants=['b'],destinations=['workshop'])
                w['material_objects']['tile']=o
                r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec)
                for _ in range(2):
                    self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                    self.assertEqual(r.step('a')['attempt'],'ORIENT')
                self.assertEqual(len(sounds),1)
                sound_form,=r.ledger.actor('a')[1]['forms']
                stage['kind']='free'
                r.step('a',requested_action='SING')
                for _ in range(2):self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage['notice']=True;self.assertEqual(r.step('a')['status'],'PERFORMED');stage['notice']=False
                stage['kind']='trial';self.assertEqual(r.step('a')['attempt'],'SING')
                stage.update(kind='free',takeup=True);self.assertEqual(r.step('a')['status'],'PERFORMED');stage['takeup']=False
                projects=r.ledger.actor('a')[1]['projects'];self.assertEqual(len(projects),1)
                pid=projects[0]['id']
                stage['kind']='read';self.assertEqual(r.step('a')['attempt'],'INSPECT')
                self.assertTrue(seen);seen.clear()
                r.step('a',requested_action='INSPECT',object_ref=refs['terms_notice_ref'])
                stage['kind']='accept';self.assertEqual(r.step('a')['status'],'PERFORMED')
                self.assertFalse(history(r.ledger.world()[1])[4])
                stage['kind']='paid'
                with self.assertRaisesRegex(ValueError,'OCCASION_COURSE_CANNOT_BE_EXTERNALLY_REBOUND'):
                    r.plan('a',object_ref='unrelated')
                self.assertTrue(seen);seen.clear()
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                self.assertTrue(seen);self.assertEqual(seen[0]['project_id'],pid)
                self.assertTrue(seen[0]['project_not_identical_to_wage_purpose'])
                w=r.ledger.world()[1];row=history(w)[4][drop_in_ref('song',2)]['a']
                self.assertEqual(row['paid_service_basis']['wage_paid'],.25)
                stage['kind']='rest'
                opening_clock=r.ledger.world()[1]['clock']
                opening_actor=deepcopy(r.ledger.actor('a')[1])
                opening_events=len(r.ledger.events())
                opening_world=deepcopy(r.ledger.world()[1])
                self.assertLess(opening_clock,22)
                if recover:
                    # This is an actual callback-selected act, not a background label.
                    result=r.step('a')
                    self.assertEqual((result['attempt'],result['status']),('REST','PERFORMED'))
                    self.assertEqual(len(r.ledger.events()),opening_events+1)
                    self.assertGreater(r.ledger.actor('a')[1]['body']['rest'],opening_actor['body']['rest'])
                    self.assertGreater(r.ledger.world()[1]['clock'],opening_clock)
                    self.assertLessEqual(r.ledger.world()[1]['clock'],22)
                    self.assertEqual(history(r.ledger.world()[1])[4][drop_in_ref('song',2)]['a'],row)
                    self.assertEqual(r.ledger.world()[1]['accounts'],opening_world['accounts'])
                    self.assertIn(sound_form,r.ledger.actor('a')[1]['forms'])
                while r.ledger.world()[1]['clock']<22:
                    now=r.ledger.world()[1]['clock'];boundary=next_boundary(r.ledger.world()[1],22-now)
                    r.background((boundary['at'] if boundary else 22)-now)
                # Check the actual bodily gate at the independently scheduled opening.
                self.assertEqual(r.ledger.world()[1]['clock'],22)
                before=(deepcopy(r.ledger.world()),deepcopy(r.ledger.actors()),len(r.ledger.events()))
                body=r.ledger.actor('a')[1]['body']
                print('H198_RECOVERY', {'performed_rest':recover,'opening_clock':opening_clock,
                      'opening_rest':opening_actor['body']['rest'],'second_clock':22,
                      'second_rest':body['rest'],'eligibility':eligible(body,'SING')},flush=True)
                if not recover:
                    self.assertEqual(eligible(body,'SING'),(False,'FATIGUE'))
                    with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):
                        r.step('a',requested_action='SING',object_ref=drop_in_ref('song',22))
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),len(r.ledger.events())),before)
                    self.assertEqual(history(r.ledger.world()[1])[4][drop_in_ref('song',2)]['a'],row)
                    self.assertNotIn('a',history(r.ledger.world()[1])[4].get(drop_in_ref('song',22),{}))
                    self.assertEqual(r.ledger.world()[1]['accounts'],opening_world['accounts'])
                    self.assertIn(sound_form,r.ledger.actor('a')[1]['forms'])
                    self.assertEqual(r.ledger.actor('a')[1]['projects'],opening_actor['projects'])
                    self.assertTrue(r.verify()['valid'])
                    r.close()
                    r=ConstitutiveRuntime(str(db),semantic=svc)
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),len(r.ledger.events())),before)
                    self.assertTrue(r.verify()['valid'])
                    return
                self.assertEqual(eligible(body,'SING'),(True,'ELIGIBLE'))
                # Externally requested ordinary service is real paid activity,
                # but cannot supply a policy-selected project history.
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',22))['status'],'PERFORMED')
                second=history(r.ledger.world()[1])[4][drop_in_ref('song',22)]['a']
                self.assertNotEqual(row['id'],second['id'])
                old=next(p for p in r.ledger.actor('a')[1]['projects'] if p['id']==pid)
                stage['revalue']=True;seen.clear()
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=refs['wage_inquiry_notice_ref'])['status'],'PERFORMED')
                stage['revalue']=False
                self.assertEqual(len(seen),1)
                q=seen[0];b=q['compensated_course_revaluation_basis']
                self.assertEqual(q['project_id'],pid)
                self.assertEqual(b['own_statement']['received_service_wage_total'],'0.50000')
                self.assertTrue(b['statement_total_not_attributed_to_project'])
                self.assertEqual(b['prior_own_settled_occasion_ref'],row['id'])
                self.assertEqual(b['own_contribution_line'],b['own_statement']['recent_own_service_lines'][0])
                self.assertEqual(b['own_contribution_line']['received_at_performance'],'0.25000')
                self.assertEqual(b['own_statement']['recent_own_service_lines'][1]['service_ref'],second['id'])
                a=r.ledger.actor('a')[1];self.assertEqual(len(a['projects']),1)
                new=a['projects'][0];self.assertEqual(new['id'],pid)
                self.assertEqual(new['priority'],old['priority']+.2)
                self.assertEqual(new['object'],old['object']);self.assertEqual(new['means'],old['means'])
                self.assertEqual(new['history'][-1]['compensated_course_revaluation']['basis'],b)
                self.assertIn(sound_form,a['forms'])
                stage['kind']='listen_formed'
                self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                self.assertEqual(r.step('a')['attempt'],'ORIENT')
                self.assertTrue(alternatives[-1][0])
                self.assertTrue(any(q.get('project_id')==pid and q.get('operation')=='SING' for q in alternatives[-1][1]))
                self.assertEqual(r.ledger.actor('a')[1]['projects'][0]['priority'],new['priority'])
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
