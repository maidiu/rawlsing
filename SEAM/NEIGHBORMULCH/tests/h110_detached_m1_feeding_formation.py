"""Actual nourished body and orientation admit distinct food-contact forms."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY,FEED_POLICY,FEED_KIND
from um_sorok_organism.historical_formation import historical_form_standing
from test_h42_m2_dependent_care import fixture,do
FORM='food-contact-formation'

class FeedingFormation(unittest.TestCase):
    def test_food_contact_and_particular_feeder_not_comfort_touch(self):
        phase='first';offered=[]
        def model(task,p):
            if task=='actor_attempt':
                recruited={q['id'] for q in p['situated']['recruited']}
                if phase=='first' or FORM in recruited:
                    for q in p['practical_options']:
                        if q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia' and phase=='first':
                    rows=[b for b in p.get('historically_possible_contact_formations',[]) if b.get('contact_kind')==FEED_KIND and bool(b.get('particular_care_basis'))==(mode in ('named','named_other','named_care'))]
                    offered.extend(rows)
                    if rows and mode!='abstain':
                        b,=rows;part=b.get('particular_care_basis');f={'id':FORM,'kind':'MEDIATOR','content':'A tacit relation to the experienced material feeding quality.','cues':['feeding_contact_quality:'+b['contact_quality']],'enables':['ORIENT'],'scope':{'counterpart':part['counterpart_ref']} if part else {},'access':'tacit'}
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':f,'contact_orientation_basis_ref':b['id'],'formation_basis':{'experience_ref':b['orientation_experience_ref'],'cue_refs':[b['orientation_cue_ref']],'prior_episode_refs':[b['contact_episode_ref']],'source_form_refs':[],'retain_named_prior_episode_witnesses':True}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('anonymous','abstain','named','named_other','named_care','care','different','saturated'):
                phase='first';offered.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();child=next(a for a in p if a['id']=='nadia');child['body']['nutrition']=1. if mode=='saturated' else .3
                    for a in ('mother','father'):w['holdings'].setdefault(a,{})['food']=3.
                    for site in ('home','workshop'):
                        w['sites'][site]['direct_care_contact']={'policy':POLICY,'source_ref':'care-'+site,'quality':'smooth','threshold':.2}
                        w['sites'][site]['direct_feeding_contact']={'policy':FEED_POLICY,'source_ref':'feed-'+site,'quality':'rough' if mode=='different' and site=='workshop' else 'smooth','threshold':.2}
                    r.ledger.initialize(w,p);self.assertEqual(do(r,'mother','FEED','nadia')['status'],'PERFORMED');self.assertEqual(r.step('nadia')['attempt'],'ORIENT')
                    a=r.ledger.actor('nadia')[1];expected=mode not in ('saturated','abstain');self.assertEqual(FORM in a['forms'],expected);self.assertEqual(len(offered),0 if mode=='saturated' else 1)
                    if expected:
                        f=a['forms'][FORM];self.assertTrue(historical_form_standing(a,f));bad=deepcopy(a);next(e for e in bad['lived_genesis_episodes'] if e['id']==offered[0]['contact_episode_ref'])['received_relief']={};self.assertFalse(historical_form_standing(bad,f))
                    phase='later';giver='mother'
                    if mode=='different':self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                    elif mode in ('anonymous','named_other'):self.assertEqual(do(r,'father','MOVE',obj='home')['status'],'PERFORMED');giver='father'
                    self.assertEqual(do(r,giver,'CARE' if mode in ('care','named_care') else 'FEED','nadia')['status'],'PERFORMED')
                    if mode in ('care','named_care'):
                        from um_sorok_organism.constitution import actor_access,materialize,compose
                        w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1];access=actor_access(a,w)
                        access.cues.append({'id':'unqualified-contact-tag','kind':'ordinary_touch','tags':['feeding_contact_quality:smooth'],'clock':w['clock'],'location':'home','modality':'tactile'})
                        self.assertNotIn(FORM,{f['id'] for f in compose(materialize(a,w),access).recruited})
                    self.assertEqual(r.step('nadia')['attempt'],'ORIENT' if mode in ('anonymous','named') else 'WAIT');self.assertFalse(r.ledger.actor('nadia')[1]['projects']);self.assertTrue(r.verify()['valid'])
                finally:r.close()
