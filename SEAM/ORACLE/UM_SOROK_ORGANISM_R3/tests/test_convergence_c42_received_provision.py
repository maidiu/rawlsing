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
from modern_generation_port_r28 import ModernDevelopmentOwner,bind_checkpoint_expectation_sources,bind_prospective_policy,policy_check
from developmental_recursion.contracts import EventProposal,RecursionRefusal

class ReceivedProvision(unittest.TestCase):
    def test_own_received_delivery_election(self):
        for mode in ('seen_full','unseen','wrong_result','wrong_recipient'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                state={'source':'GIVER_HELD_FOOD','phase':'origin','count':0}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id'];phase=state['phase']
                    if task=='actor_attempt':
                        if phase=='inspect' and aid=='mother':
                            q,=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK']
                            return {'task':task,'practical_option_id':q['option_id']}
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
                    from um_sorok_organism.prospective_course_statement import DESK_POLICY
                    r.post_sourcefree_own_course_desk({'policy':DESK_POLICY,'source_ref':'fictional public service','site':'home','at_world_clock':w['clock']})
                    r.background(1,[],electing_actor_ids=['mother'])
                    if mode!='unseen':
                        state['phase']='inspect';self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    w=r.ledger.world()[1];n=len(w['material_provisioning_periods']);self.assertEqual(n,1)
                    rule={'scope':'ORDINARY_OWN','operation':'FEED','course':'OTHER','recipient_ref':'nadia' if mode!='wrong_recipient' else 'someone-else','project_ref':'care','material_food_source':state['source'],'received_provision':{'result':'SHORTFALL' if mode=='wrong_result' else 'FULL_DELIVERY'}}
                    policy={'actions':[{'action':'WAIT'}],'prospective_courses':[rule]}
                    owner=ModernDevelopmentOwner(r,'mother',Path(d)/'operations.sqlite',sourcefree_attested=True,qualified_interval_cuts=True)
                    try:
                        before=owner.snapshot();old=r.semantic
                        read,=owner.resolve_analytic_reads([{'kind':'ACTOR_PROSPECTIVE_COURSES','actor':'mother','days':2}]);self.assertEqual(read['source']['current_state'],before.state_hash)
                        selected=bind_prospective_policy(policy['prospective_courses'],read['value']);self.assertEqual(bool(selected),mode=='seen_full')
                        circumstances={'policies':{'mother':policy}}
                        proposal=EventProposal('care-beat',before.clock+3,'CONTINUE_ACTOR_LIFE',(owner.source_ref,),('mother',),circumstances,{'mode':'ACTUAL','span':2})
                        result=owner.realize('care-beat',proposal,before);after=r.ledger.world()[1]
                        self.assertGreaterEqual(result.consequences['local_semantic_tasks']['prospective_course_election'],1)
                        self.assertIs(r.semantic,old)
                        self.assertEqual(result.after.clock,before.clock+3)
                        if mode!='seen_full':self.assertEqual(after['holdings'],w['holdings']);self.assertEqual(len(after['material_provisioning_periods']),n)
                        else:
                            periods=after['material_provisioning_periods'][n:];self.assertEqual(len(periods),2);self.assertEqual(sum(p['consumed_food_units'] for p in periods),2.);self.assertTrue(all(p['origin']==state['source'] and p['source_ref']==routine['id'] for p in periods))
                        self.assertEqual(owner.realize('care-beat',proposal,before).document(),result.document());self.assertEqual(r.ledger.world()[1],after)
                    finally:owner.close()
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
