"""The caregiver's acquired significance follows its real material means.
No forced election, no inferred subjective theory of ownership.
"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.prospective_course_selection import prospective_course_packet

class FeedingMeans(unittest.TestCase):
    def test_distinct_acquired_feeding_means(self):
        for mode in ('held','shared','abstain'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                state={'source':'GIVER_HELD_FOOD','phase':'origin','count':0}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id'];phase=state['phase']
                    if task=='actor_attempt':
                        if aid=='mother':
                            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q.get('selected_feeding_source')==state['source']]
                            return {'task':task,'practical_option_id':q['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='prospective_course_election':
                        q,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        self.assertEqual(q['particular_feeding_means']['material_food_source'],state['source'])
                        alt,=q['situated_course_alternatives']
                        if mode=='shared':self.assertFalse(any(x.get('expectation_ref')==state['expectation'] for x in alt.get('course_affective_organizations',[])))
                        else:self.assertIn(state['expectation'],[x['expectation_ref'] for x in alt['course_affective_organizations']])
                        return {'task':task,'selected_option_ids':[] if mode=='abstain' else [q['option']['option_id']]}
                    if task!='development':raise AssertionError(task)
                    if aid!='mother':return {'task':task,'candidates':[]}
                    cs=[]
                    if phase=='appraise':
                        q=next(q for q in p['historically_possible_delayed_appraisals'] if q['expectation_ref']==state['expectation'])
                        cs.append({'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_SUPPORTED'})
                    if phase=='affect':
                        q=next(q for q in p['historically_possible_activity_affects'] if q['expectation_ref']==state['expectation'] and q['object_affect_ref'] is None)
                        cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'sustaining another life','personal_sense':'This nourishment matters even as I tire.','course_orientation':'WITHHOLD'})
                    if phase=='train' or (phase=='affect' and mode!='shared'):
                        cs.extend({'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED')
                    return {'task':task,'candidates':cs}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY;w['holdings']={'mother':{'food':10.}}
                    m=adult('mother','Mother');m['projects']=[{'id':'care','object':'nourishment','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active','expected_difference':{'feature':'nutrition','direction':'MORE','sign_tags':['nadia']}}]
                    n=newborn('nadia','Nadia');n['body'].update(comfort=.12,nutrition=.15)
                    r.ledger.initialize(w,[m,n])
                    self.assertEqual(r.step('mother')['status'],'PERFORMED');state.update(expectation=r.ledger.actor('mother')[1]['expectations'][0]['id'],phase='appraise')
                    self.assertEqual(r.step('mother')['status'],'PERFORMED');state['phase']='affect';self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    if mode=='shared':
                        state.update(source='SHARED_SITE_FOOD',phase='train')
                        for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    a=r.ledger.actor('mother')[1];w=r.ledger.world()[1];routine,=a['projects'][0]['recurrent_routines'];self.assertEqual(routine['food_origin'],state['source'])
                    result=r.background(2,[],electing_actor_ids=['mother']);after=r.ledger.world()[1]
                    if mode=='abstain':self.assertEqual(after['holdings'],w['holdings']);self.assertFalse(after['material_provisioning_periods'])
                    else:
                        p=after['material_provisioning_periods'][-1];self.assertEqual((p['origin'],p['consumed_food_units']),(state['source'],2.));self.assertEqual(p['source_ref'],routine['id'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
