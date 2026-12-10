"""Actual acquired end can recruit a paid means without becoming identical to pay."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h179_compensated_cultural_contribution import paid_habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history

class CompensatedProjectChoice(unittest.TestCase):
    def test_free_life_formation_then_distinct_paid_means_and_free_choice(self):
        with TemporaryDirectory() as d:
            stage={'kind':'free','notice':False,'takeup':False};seen=[]
            def policy(task,p):
                if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                if task=='development':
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
                r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec)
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
                stage['kind']='withdraw';self.assertEqual(r.step('a')['status'],'PERFORMED')
                # The new context is not an automatic cue for the retained project.
                # Actual recovery and independently chosen free reenactment precede
                # renewed contextual recruitment, with no artificial body reset.
                self.assertTrue(any(p['id']==pid for p in r.ledger.actor('a')[1]['projects']))
                n=len(r.ledger.world()[1]['material_claims'])
                stage['kind']='rest'
                for _ in range(2):self.assertEqual(r.step('a')['attempt'],'REST')
                stage['kind']='free';self.assertEqual(r.step('a')['attempt'],'SING')
                stage['kind']='project_free';seen.clear()
                self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertTrue(seen);self.assertEqual(seen[0]['project_id'],pid)
                self.assertEqual(len(r.ledger.world()[1]['material_claims']),n)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
