"""Own selected call, independent care and own orientation form a lived sequence."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from test_h42_m2_dependent_care import fixture,do
FORM='own-call-contact'

class ParticularSignalContactFormation(unittest.TestCase):
    def test_particular_response_requires_actual_visible_care(self):
        phase='acquire';offers=[]
        def model(task,p):
            aid=p['actor']['id'] if 'actor' in p else None
            if task=='actor_attempt':
                if aid=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'REFUSE' if mode=='refuse' else 'CARE'}
                for q in p['practical_options']:
                    if phase=='call' and q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother':return {'task':task,'practical_option_id':q['option_id']}
                    if phase in ('acquire','orient') and q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                    if phase=='later' and q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION' and FORM in {f['id'] for f in p['situated']['recruited']}:return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='nadia' and phase=='acquire':return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                if aid=='nadia' and phase=='orient':
                    rows=[b for b in p.get('historically_possible_contact_formations',[]) if b.get('own_signal_option_ref') and b.get('particular_care_basis')];offers.extend(rows)
                    if rows and mode!='abstain':
                        b,=rows;f={'id':FORM,'kind':'MEDIATOR','content':'A tacit organization of bodily contact after a lived call.','cues':['contact_quality:'+b['contact_quality']],'enables':['ORIENT'],'scope':{'counterpart':b['particular_care_basis']['counterpart_ref']},'access':'tacit'}
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':f,'contact_orientation_basis_ref':b['id'],'formation_basis':{'experience_ref':b['orientation_experience_ref'],'cue_refs':[b['orientation_cue_ref']],'prior_episode_refs':[b['contact_episode_ref']],'source_form_refs':[],'retain_named_prior_episode_witnesses':True}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','abstain','requested','refuse','dark','other','later_response'):
                phase='acquire';offers.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();next(a for a in p if a['id']=='nadia')['body']['comfort']=.05
                    w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'contact-home','quality':'gentle pressure','threshold':.2}
                    if mode=='dark':w['sites']['home']['ordinary_environment']={'source_ref':'dark-after-call','origin_clock':0,'phases':[{'ticks':3,'light':'lit','sound_path':'audible'},{'ticks':20,'light':'dark','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);do(r,'mother','CARE','nadia');self.assertEqual(r.step('nadia')['attempt'],'ORIENT');self.assertTrue(r.ledger.actor('nadia')[1]['co_regulation_orientations'])
                    phase='call';x=do(r,'nadia','SIGNAL','mother') if mode=='requested' else r.step('nadia');self.assertEqual(x['attempt'],'SIGNAL');self.assertEqual(x['status'],'PARTIAL' if mode=='refuse' else 'PERFORMED')
                    phase='orient';x=r.step('nadia');self.assertEqual(x['attempt'],'WAIT' if mode=='refuse' else 'ORIENT');self.assertEqual(len(offers),1 if mode in ('formed','abstain','other','later_response') else 0)
                    a=r.ledger.actor('nadia')[1];self.assertEqual(FORM in a['forms'],mode in ('formed','other','later_response'));self.assertFalse(a['projects'])
                    if mode in ('formed','other','later_response'):
                        f=a['forms'][FORM];self.assertTrue(historical_form_standing(a,f));bad=deepcopy(a);next(p for p in bad['evidence_paths'] if p['event']==offers[0]['contact_event_ref'])['practical_option_ref']='forged';self.assertFalse(historical_form_standing(bad,f))
                    if mode=='dark':
                        self.assertEqual(len(a['experienced_care_events']),1)
                    phase='later';
                    if mode=='other':do(r,'father','MOVE',obj='home')
                    if mode=='later_response':self.assertEqual(do(r,'nadia','SIGNAL','mother')['status'],'PERFORMED')
                    else:do(r,'father' if mode=='other' else 'mother','CARE','nadia')
                    self.assertEqual(r.step('nadia')['attempt'],'ORIENT' if mode in ('formed','later_response') else 'WAIT');self.assertTrue(r.verify()['valid'])
                finally:r.close()
