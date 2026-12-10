"""A nonlexical received contact and own bodily exercise can reorganize later activity."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import actor_access,materialize,compose
from test_h42_m2_dependent_care import fixture,do
FORM='contact-orientation-formation'
class ParticularContactFormation(unittest.TestCase):
    def test_named_care_not_other_contact_or_mere_presence(self):
        phase='first';offered=[]
        def model(task,p):
            if task=='actor_attempt':
                recruited={q['id'] for q in p['situated']['recruited']}
                if phase=='first' or FORM in recruited:
                    for q in p['practical_options']:
                        if q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                rows=p.get('historically_possible_contact_formations',[])
                if p['actor']['id']=='nadia' and phase=='first' and rows:
                    named=[b for b in rows if b.get("particular_care_basis")]
                    if not named:return {"task":task,"candidates":[]}
                    b,=named;offered.append(b)
                    if mode!='abstain':
                        f={'id':FORM,'kind':'TENSION' if mode=='inhibit' else 'MEDIATOR','content':'A provisional tacit orientation to the quality of contact.','cues':['contact_quality:'+b['contact_quality']], 'enables':[] if mode=='inhibit' else ['ORIENT'],'scope':{'counterpart':b['particular_care_basis']['counterpart_ref']},'access':'tacit'}
                        if mode=='inhibit':f['tendencies']=[{'action':'ORIENT','polarity':'WITHHOLD'}]
                        if mode=='forged':f['scope']={'counterpart':'father'}
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':f,'contact_orientation_basis_ref':b['id'],'formation_basis':{'experience_ref':b['orientation_experience_ref'],'cue_refs':[b['orientation_cue_ref']],'prior_episode_refs':[b['contact_episode_ref']],'source_form_refs':[],'retain_named_prior_episode_witnesses':True}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('formed','abstain','inhibit','different','forged','other','dark'):
                phase='first';offered.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();next(a for a in p if a['id']=='nadia')['body']['comfort']=.25
                    for site,quality in [('home','gentle pressure'),('workshop','firm pressure' if mode=='different' else 'gentle pressure')]:
                        w['sites'][site]['direct_care_contact']={'policy':POLICY,'source_ref':'contact-'+site,'quality':quality,'threshold':.2};w['sites'][site]['ordinary_environment']={'source_ref':'dark-'+site,'origin_clock':0,'phases':[{'ticks':20,'light':'dark' if site=='workshop' and mode=='dark' else 'lit','sound_path':'audible'},{'ticks':20,'light':'lit' if site=='workshop' and mode=='dark' else 'dark','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);do(r,'mother','CARE','nadia')
                    if mode=='forged':
                        from um_sorok_organism.development import InvalidDevelopment
                        before=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_SCOPE'):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),before);self.assertEqual(len(offered),1);self.assertTrue(r.verify()['valid']);continue
                    x=r.step('nadia');self.assertEqual(x['attempt'],'ORIENT');self.assertEqual(len(offered),1)
                    a=r.ledger.actor('nadia')[1];self.assertEqual(FORM in a['forms'],mode not in ('abstain','forged'));self.assertFalse(a['projects']);self.assertEqual(a['body']['language'],0.)
                    if FORM in a['forms']:
                        f=a['forms'][FORM];self.assertTrue(historical_form_standing(a,f));self.assertEqual(f['historical_formation']['contact_orientation_basis']['particular_care_basis']['counterpart_ref'],'mother');bad_care=deepcopy(a);bad_care['experienced_care_events']=[];self.assertFalse(historical_form_standing(bad_care,f));bad=deepcopy(a);bad['participation_history']=[p for p in bad['participation_history'] if p['id']!=offered[0]['contact_participation_ref']];self.assertFalse(historical_form_standing(bad,f))
                    phase='later'
                    if mode in ('different','dark'):self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');giver='mother'
                    elif mode=='other':self.assertEqual(do(r,'father','MOVE',obj='home')['status'],'PERFORMED');giver='father'
                    else:giver='mother'
                    self.assertEqual(do(r,giver,'CARE','nadia')['status'],'PERFORMED');x=r.step('nadia');self.assertEqual(x['attempt'],'ORIENT' if mode=='formed' else 'WAIT')
                    self.assertFalse(r.ledger.actor('nadia')[1]['projects']);self.assertTrue(r.verify()['valid'])
                finally:r.close()
