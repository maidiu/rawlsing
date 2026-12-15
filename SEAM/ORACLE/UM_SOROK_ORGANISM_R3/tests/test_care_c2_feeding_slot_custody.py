"""No caller-authored replacement of a declined acquired feeding course."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY

class FeedingSlotCustody(unittest.TestCase):
    def test_only_exact_particular_acquired_slot_is_reserved(self):
        for control in ('same_slot','other_recipient','other_provider','other_supply'):
            with self.subTest(control=control),TemporaryDirectory() as d:
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='prospective_course_election':
                        q,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        self.assertEqual(q['particular_care_recipient_ref'],'nadia')
                        return {'task':task,'selected_option_ids':[]}
                    if p['actor']['id']!='mother':
                        return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
                    if task=='actor_attempt':
                        q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care:mother'
                            and q['world_request']['addressed_party_ref']=='nadia' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                        return {'task':task,'practical_option_id':q['option_id']}
                    if task=='development':
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,
                            'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}] if rows else []}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,a=family(True);w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    a['mother']['projects'][0]['addressed_party_ref']='nadia'
                    w['holdings']={'mother':{'food':8.},'father':{'food':8.}}
                    a['nadia']['body']['nutrition']=.15;a['sibling']['body']['nutrition']=.15
                    r.ledger.initialize(w,list(a.values()))
                    for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    routine,=[q for p in r.ledger.actor('mother')[1]['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='FEED']
                    giver='father' if control=='other_provider' else 'mother'
                    recipient='sibling' if control=='other_recipient' else 'nadia'
                    supply='SHARED_SITE_FOOD' if control=='other_supply' else 'GIVER_HELD_FOOD'
                    start=r.ledger.world()[1]['clock']
                    src=r.register_historical_routine_source({'kind':'QUALIFIED_MATERIAL_FEEDING','actor':giver,'location':'home',
                        'start_clock':start,'end_clock':start+2,'max_hours_per_active_day':1.,
                        'description':'Independent authored historical process, not an election'})
                    p={'kind':'QUALIFIED_MATERIAL_FEEDING','actor':giver,'recipient':recipient,'location':'home',
                       'source_ref':src['source_ref'],'supply_origin':supply,'hours_per_active_day':1.,
                       'provisional_exposure_fraction':1.,'food_units_per_active_day':.5}
                    self.assertNotEqual(p['source_ref'],routine['id'])
                    before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    if control=='same_slot':
                        with self.assertRaisesRegex(ValueError,'PROSPECTIVE_BASELINE_DUPLICATES_ACQUIRED_FEEDING_SLOT'):
                            r.background(2,[p],electing_actor_ids=['mother'])
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    else:
                        result=r.background(2,[p],electing_actor_ids=['mother'])
                        settlement,=result['prospective_course_material_settlements']
                        q,=[q for q in settlement['outcomes'] if q['source_ref']==routine['id']]
                        self.assertEqual(q['status'],'NOT_ELECTED')
                        after=r.ledger.world()[1]
                        row,=[q for q in after['material_provisioning_periods'] if q['source_ref']==p['source_ref']]
                        self.assertEqual((row['giver'],row['recipient'],row['consumed_food_units']),(giver,recipient,1.))
                        self.assertEqual(after['public_history'],before[0][1]['public_history'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
