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
        for mode in ('accept','decline','no_prior','different_giver','forged','responded','responded_decline','responded_forged'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'phase':'origin','offers':[]}
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        if mode.startswith('responded') and p.get('actor',{}).get('id')=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'CARE'}
                        if p.get('actor',{}).get('id')=='nadia' and stage['phase']=='call':
                            rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                            self.assertEqual(len(rows),1);self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'WITHHOLD')
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
                    if stage['phase']=='acquire':
                        from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
                        return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                    if stage['phase']=='call':
                        kind='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT' if mode.startswith('responded') else 'PARTICULAR_CALL_NONRESPONSE_AFFECT'
                        rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                        self.assertEqual(len(rows),1);stage['call_offers']=deepcopy(rows)
                        if mode=='responded_decline':return {'task':task,'candidates':[]}
                        b=deepcopy(rows[0])
                        if mode=='responded_forged':b['particular_call_relief_source']['care_ref']='invented'
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'unfinished appeal','personal_sense':'An actual unsettled solicitation can acquire a different significance.','course_orientation':'APPROACH'}]}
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
                    self.assertEqual(len(stage['offers']),int(mode in ('accept','decline','responded','responded_decline','responded_forged')))
                    a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    later=[f for f in a['forms'].values() if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECONSTITUTED_PARTICULAR_CARE']
                    self.assertEqual(len(later),int(mode in ('accept','responded','responded_decline','responded_forged')))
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
                        stage['phase']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                        view=r.situated('nadia');rows=[q for o in view['candidate_actions'] for q in o.get('practical_alternatives',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                        self.assertEqual(len(rows),1)
                        annotation=rows[0]['particular_care_affective_currents_analytic_only'];self.assertEqual(annotation['status'],'WITHHOLD')
                        self.assertEqual([q['form_ref'] for q in annotation['currents']],[f['id']])
                        from um_sorok_organism.co_regulation_history import choose_historically_situated_signal
                        from um_sorok_organism.plural_care_paths import plural_addressed_signal_choice
                        needy={'comfort':.1,'nutrition':.1,'rest':.1}
                        for chooser in (choose_historically_situated_signal,plural_addressed_signal_choice):self.assertIsNone(chooser([{'action':'SIGNAL','practical_alternatives':rows}],needy))
                        stage['phase']='call'
                        if mode=='responded_forged':
                            before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                            with self.assertRaises(ValueError):r.step('nadia')
                            self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before);self.assertEqual(len(stage['call_offers']),1);self.assertTrue(r.verify()['valid']);continue
                        x=r.step('nadia');self.assertEqual(x['attempt'],'SIGNAL')
                        self.assertEqual(x['status'],'PERFORMED' if mode.startswith('responded') else 'PARTIAL')
                        aa=r.ledger.actor('nadia')[1];path=aa['evidence_paths'][-1]
                        self.assertEqual(path['selected_particular_care_affective_currents_analytic_only'],annotation)
                        kind='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT' if mode.startswith('responded') else 'PARTICULAR_CALL_NONRESPONSE_AFFECT'
                        newer=[f for f in aa['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')==kind]
                        if mode=='responded_decline':self.assertEqual(newer,[]);self.assertTrue(r.verify()['valid']);continue
                        self.assertEqual(len(newer),1);n=newer[0];self.assertEqual(n['lived_affect']['depth'],3)
                        self.assertTrue(lived_affect_standing(materialize(aa,r.ledger.world()[1]),n))
                        cut=deepcopy(aa);cut['co_regulation_orientations'][0]['response_history']=[]
                        self.assertFalse(lived_affect_standing(materialize(cut,r.ledger.world()[1]),n))
                        self.assertTrue(lived_affect_standing(materialize(cut,r.ledger.world()[1]),f))
                        if mode=='responded':
                            cut=deepcopy(aa);ref=n['lived_affect']['basis']['particular_call_relief_source']['care_ref'];cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['id']!=ref]
                            self.assertFalse(lived_affect_standing(materialize(cut,r.ledger.world()[1]),n))
                        rows=[q for o in r.situated('nadia')['candidate_actions'] for q in o.get('practical_alternatives',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                        self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
