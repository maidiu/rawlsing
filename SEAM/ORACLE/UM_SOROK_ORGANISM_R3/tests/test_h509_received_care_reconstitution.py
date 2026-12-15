"""Distinct sites and personally received care, not assumed attachment transfer."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from tests.test_h39_m2_dependent_mobility import mobility_world

class ReceivedCareReconstitution(unittest.TestCase):
    def test_distinct_undergone_care_can_constitute_new_scope(self):
        for mode in ('accept','decline','no_prior','different_giver','forged'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'phase':'origin','offers':[]}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
                    kind='RECEIVED_PARTICULAR_CARE' if stage['phase']=='origin' else 'RECONSTITUTED_PARTICULAR_CARE'
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage['phase']=='later':stage['offers']=deepcopy(rows)
                    if (stage['phase']=='origin' and mode=='no_prior') or (stage['phase']=='later' and mode in ('decline','no_prior','different_giver')) or not rows:return {'task':task,'candidates':[]}
                    q,=rows;q=deepcopy(q)
                    if mode=='forged' and stage['phase']=='later':q['cross_setting_care_reconstitution']['prior_scope']['giver_ref']='father'
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular affect',
                        'personal_sense':'Bodily significance in this actual relation.','course_orientation':'APPROACH' if stage['phase']=='origin' else 'WITHHOLD'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.20
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                    a=r.ledger.actor('nadia')[1];roots=[f for f in a['forms'].values() if f.get('lived_affect')]
                    self.assertEqual(len(roots),0 if mode=='no_prior' else 1)
                    stage['phase']='travel'
                    self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                    if roots:
                        a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                        self.assertNotIn(roots[0]['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                    if mode=='different_giver':self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    stage['phase']='later';giver='father' if mode=='different_giver' else 'mother'
                    if mode=='forged':
                        before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaises(ValueError):r.step(giver,requested_action='CARE',target='nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                        self.assertEqual(len(stage['offers']),1);self.assertTrue(r.verify()['valid']);continue
                    self.assertEqual(r.step(giver,requested_action='CARE',target='nadia')['status'],'PERFORMED')
                    self.assertEqual(len(stage['offers']),int(mode in ('accept','decline')))
                    a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    later=[f for f in a['forms'].values() if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECONSTITUTED_PARTICULAR_CARE']
                    self.assertEqual(len(later),int(mode=='accept'))
                    if later:
                        f=later[0];b=f['lived_affect']['basis']
                        self.assertEqual(f['scope'],{'locations':['workshop'],'counterpart':'mother'})
                        self.assertEqual(f['lived_affect']['depth'],2);self.assertEqual(a['forms'][roots[0]['id']],roots[0])
                        self.assertEqual(f['lived_affect']['course_orientation'],'WITHHOLD')
                        self.assertTrue(lived_affect_standing(materialize(a,w),f))
                        self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                        for ev in (b['current_event_ref'],roots[0]['lived_affect']['basis']['current_event_ref']):
                            cut=deepcopy(a);cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['event_ref']!=ev]
                            self.assertFalse(lived_affect_standing(materialize(cut,w),f))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
