"""Changing actual material supply, not an authored sensory sequence."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import FEED_ORIGIN_POLICY,FEED_KIND
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do
FORM='held-food-quality'

class FoodOriginContact(unittest.TestCase):
    def test_actual_stock_transition_changes_experienced_quality(self):
        stage='first';packets=[]
        def model(task,p):
            if task=='actor_attempt':
                if stage=='first' or FORM in {f['id'] for f in p['situated']['recruited']}:
                    for q in p['practical_options']:
                        if q.get('contact_kind')==FEED_KIND:return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia':packets.append(deepcopy(p['experience']))
                if p['actor']['id']=='nadia' and stage=='first':
                    rows=[b for b in p.get('historically_possible_contact_formations',[]) if b.get('contact_kind')==FEED_KIND and not b.get('particular_care_basis')]
                    if rows:
                        b,=rows;f={'id':FORM,'kind':'MEDIATOR','content':'A provisional acquired material quality.','cues':['feeding_contact_quality:'+b['contact_quality']],'enables':['ORIENT'],'scope':{},'access':'tacit'}
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':f,'contact_orientation_basis_ref':b['id'],'formation_basis':{'experience_ref':b['orientation_experience_ref'],'cue_refs':[b['orientation_cue_ref']],'prior_episode_refs':[b['contact_episode_ref']],'source_form_refs':[],'retain_named_prior_episode_witnesses':True}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('different','same','unmodeled','malformed'):
                stage='first';packets.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['holdings']['mother']['food']=1.;w['holdings']['father']={'food':1.}
                    w['sites']['home'].update(food=1.,shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1')
                    table={'GIVER_HELD_FOOD':{'quality':'smooth','threshold':.2}}
                    if mode!='unmodeled':table['SHARED_SITE_FOOD']={'quality':'smooth' if mode=='same' else 'rough','threshold':.2}
                    if mode=='malformed':table['SHARED_SITE_FOOD']['threshold']=True
                    w['sites']['home']['direct_feeding_contact']={'policy':FEED_ORIGIN_POLICY,'source_ref':'finite-stock-qualities','qualities_by_origin':table}
                    r.ledger.initialize(w,p)
                    if mode=='malformed':
                        before=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaisesRegex(ValueError,'INVALID_ORIGIN_QUALITY'):do(r,'mother','FEED','nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),before);continue
                    self.assertEqual(do(r,'mother','FEED','nadia')['status'],'PERFORMED');self.assertEqual(r.step('nadia')['attempt'],'ORIENT');self.assertIn(FORM,r.ledger.actor('nadia')[1]['forms'])
                    stage='later';self.assertEqual(do(r,'mother','FEED','nadia')['status'],'PERFORMED');w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                    self.assertEqual([q['food_source'] for q in w['material_feeding_events']],['GIVER_HELD_FOOD','SHARED_SITE_FOOD'])
                    signs=[c for c in actor_access(a,w).cues if c['kind']==FEED_KIND]
                    self.assertEqual([c['contact_quality'] for c in signs],[] if mode=='unmodeled' else ['smooth' if mode=='same' else 'rough'])
                    if signs:
                        self.assertNotIn('food_source',signs[0]);self.assertNotIn('origin',signs[0]);self.assertNotIn('care_contact_policy_digest',signs[0])
                        bad=deepcopy(w);bad['sites']['home']['direct_feeding_contact']['qualities_by_origin']['SHARED_SITE_FOOD']['quality']='forged';self.assertFalse(any(c['kind']==FEED_KIND for c in actor_access(a,bad).cues))
                    self.assertEqual(r.step('nadia')['attempt'],'ORIENT' if mode=='same' else 'WAIT')
                    self.assertEqual(do(r,'father','MOVE',obj='home')['status'],'PERFORMED');self.assertEqual(do(r,'father','FEED','nadia')['status'],'PERFORMED');self.assertEqual(r.step('nadia')['attempt'],'ORIENT')
                    w=r.ledger.world()[1];self.assertEqual([q['food_source'] for q in w['material_feeding_events']],['GIVER_HELD_FOOD','SHARED_SITE_FOOD','GIVER_HELD_FOOD']);self.assertEqual(w['sites']['home']['food'],0.);self.assertTrue(r.verify()['valid'])
                finally:r.close()
