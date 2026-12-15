"""Native symbolic participation into particular, independently elected care."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing

class ParticularCare(unittest.TestCase):
    def test_native_particular_care(self):
        self.arm(False)

    def test_native_inhabited_recurrence_particular_company(self):
        self.arm(True)

    def test_native_revised_symbolic_relation_particular_care(self):
        self.arm(False,revised=True)

    def arm(self,inhabited,revised=False):
        state={'stage':'recurrence','count':0}
        def cb(task,p):
            if task=='expression':
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':return {'task':task,'speech':'One can make space for another.'}
                return {'task':task,'surface':'Ordinary life.'}
            aid=p.get('actor',{}).get('id');stage=state['stage']
            if task=='actor_attempt':
                if aid=='b':
                    if stage in ('address','revise'):
                        q,=[q for q in p['addressed_lexical_options'] if q['world_request'].get('addressed_party_ref')=='a' and q.get('project_id') is None]
                        return {'task':task,'practical_option_id':q['option_id'],'speech_intent':'Speak to A.'}
                    return {'task':task,'action':'WAIT'}
                if stage=='elect':
                    o,q=next((o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if o['operation']=='REST' and q['source_form_ref']=='recurrence')
                    return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                if stage=='care':
                    q,=[q for q in p['practical_options'] if q['operation']=='CARE' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='b']
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'REST'}
            e=p['experience'];cs=[]
            if aid!='a':return {'task':task,'candidates':[]}
            if stage=='recurrence' and e.get('own_action')=='REST' and e.get('status')=='PERFORMED':
                state['count']+=1;n=state['count']
                if n in (1,2):
                    sign=next(q for q in e['perceived_cues'] if q.get('source_actor')=='a' and q['kind']=='performed_rest')
                    cs=[{'kind':'ADD_FORM','form':{'id':'movement'+str(n),'kind':'TENSION','content':'Movement can continue' if n==1 else 'Movement can pause','cues':['performed_rest'],'enables':['REST'],'strength':.05,'scope':{'locations':['home']},'tendencies':[{'action':'REST','polarity':'APPROACH' if n==1 else 'WITHHOLD'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
                if n==12:
                    q=p['historically_possible_coactivation_motifs'][0]
                    cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':q['id'],'motif':{'source_forms':['movement1','movement2'],'locations':['home'],'cue_terms':[],'effects':[{'kind':'RELATION_MEDIATION','source':'movement1','target':'movement2','relation':'SUPPORTS','mediated_action':'REST','polarity':'APPROACH'}]}}]
                if n==25:
                    q,=p['historically_possible_recurrent_formations']
                    cs=[{'kind':'ADD_FORM','form':{'id':'recurrence','kind':'TENSION','content':'Room for movement includes hesitation.','cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']},'tendencies':[{'action':'REST','polarity':'APPROACH'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[],'recurrent_configuration_basis_ref':q['id'],**({'recurrent_recruitment_mode':'INHABITED_RECEIVED_COMPANY_FIELD'} if inhabited else {})}}]
            if stage=='address' and e.get('status')=='OBSERVED' and not state.get('renewed_address'):
                q,t=next((q,t) for q in p['historically_possible_symbolic_recognitions'] for t in q['targets'] if t['form_ref']=='recurrence')
                cs=[{'kind':'ADD_FORM','form':{'id':'meaning','kind':'MEDIATOR','content':'Space for movement need not be mine alone.','cues':['speech'],'scope':{'locations':['home']},'enables':[],'access':'articulated'},'source_links':[{'source_form_ref':'recurrence','relation':'RECRUITS','direction':'FROM_NEW_FORM'}],'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[t['origin_episode_ref']],'source_form_refs':['recurrence'],'retain_current_receipt_witness':True,'symbolic_recognition_basis_ref':q['id']}}]
            if stage=='revise' and e.get('status')=='OBSERVED':
                q,=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[]) if q['basis']['source_form_ref']=='meaning' and q['basis']['target_form_ref']=='recurrence']
                self.assertIn('SUPPORTS',q['allowed_relations'])
                cs=[{'kind':'REVALUE_RELATION','relation_id':q['basis']['relation_ref'],'new_relation':'SUPPORTS','reconstitution_basis_ref':q['basis_ref']}]
            if stage=='care' and e.get('own_action')=='CARE':
                q,=[q for q in p.get('historically_possible_symbolic_participations',[]) if q['target_ref']=='recurrence'];self.assertEqual(q['receiving_care']['target'],'b')
                cs=[{'kind':'ADD_FORM','form':{'id':'particular-care','kind':'TENSION','content':'I can make space for B without losing my own movement.','cues':['coactor_present'],'scope':{'locations':['home'],'counterpart':'b'},'enables':[],'tendencies':[{'action':'CARE','polarity':'APPROACH'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],'prior_episode_refs':[q['source_episode_ref']],'source_form_refs':[q['mediator_ref'],q['target_ref']],'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,'symbolic_participation_basis_ref':q['id']}}]
            return {'task':task,'candidates':cs}
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                a=adult('a','A');a['projects']=[{'id':'care','object':'Attend to B','means':['CARE'],'addressed_party_ref':'b','status':'active'}];a['body'].update(rest=.99,nutrition=.99,comfort=.99)
                b=adult('b','B');b['body']['comfort']=.1;b['forms']['speech']={'id':'speech','actor':'b','kind':'PRACTICE','content':'Speaking','enables':['SPEAK'],'origin':['sourcefree-fictional-adult-fixture'],'cues':[],'always_recruitable':True,'scope':{},'access':'tacit','lifecycle':'ACTIVE','strength':.5}
                r.ledger.initialize(blank_world(),[a,b]);r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'fictional local speech','paths':[{'observer':'a','source_actor':'b','location':'home','from_clock':0,'through_clock':100,'hearing':True,'sound_path':'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'}]})
                for i in range(25):
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                self.assertIn('recurrence',r.ledger.actor('a')[1]['forms'])
                state['stage']='rest'
                for _ in range(8):r.step('a',requested_action='WAIT')
                if inhabited:
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1];f=a['forms']['recurrence']
                    ctx=f['historical_formation']['recurrent_recruitment_context'];self.assertEqual(ctx['company_fields'],[['b']])
                    self.assertFalse(any(q.get('kind')=='performed_rest' for q in actor_access(a,w).cues))
                    self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                    cut=deepcopy(a);cut['forms'][f['id']]['historical_formation']['recurrent_recruitment_context']['company_fields']=[[]]
                    self.assertFalse(historical_form_standing(cut,cut['forms'][f['id']]))
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                    self.assertTrue(historical_form_standing(materialize(a,w),f))
                    self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                    self.assertEqual(r.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
                    self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                    r.close();r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                    state['stage']='elect';self.assertEqual(r.step('a')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];self.assertEqual(a['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise']['source_form_ref'],f['id'])
                state['stage']='address';self.assertEqual(r.step('b')['status'],'PERFORMED')
                if revised:
                    state['stage']='revise';self.assertEqual(r.step('b')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];edge=next(l for l in a['links'] if l['source']=='meaning' and l['target']=='recurrence')
                    self.assertEqual(edge['relation'],'SUPPORTS');state['revision']=deepcopy(edge['relational_history'][-1])
                    state.update(stage='address',renewed_address=True);self.assertEqual(r.step('b')['status'],'PERFORMED')
                state['stage']='elect';self.assertEqual(r.step('a')['status'],'PERFORMED')
                state['stage']='care';self.assertEqual(r.step('a')['status'],'PERFORMED')
                a=r.ledger.actor('a')[1];w=r.ledger.world()[1];f=a['forms']['particular-care'];basis=f['historical_formation']['symbolic_participation_basis']
                self.assertTrue(historical_form_standing(materialize(a,w),f));self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                if revised:
                    rev=state['revision'];row=basis['edge']
                    self.assertEqual(row['operative_revision_ref'],rev['reconstitutive_revision']['id'])
                    self.assertEqual(row['operative_revision_event_ref'],rev['event'])
                    cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=rev['event']]
                    self.assertFalse(historical_form_standing(materialize(cut,w),f))
                    self.assertTrue(historical_form_standing(materialize(cut,w),cut['forms']['meaning']))
                    cut=deepcopy(a);edge=next(l for l in cut['links'] if l['id']==row['edge_ref']);edge['relational_history']=[];edge['relation']='RECRUITS'
                    self.assertFalse(historical_form_standing(materialize(cut,w),f))
                cut=deepcopy(a);cut['care_contribution_episodes']=[];self.assertFalse(historical_form_standing(materialize(cut,w),f))
                bad=deepcopy(w);next(q for q in bad['public_history'] if q.get('primary_occurrence_cue_ref')==basis['receiving_care']['own_sign_ref'])['target']='another';self.assertFalse(historical_form_standing(materialize(a,bad),f))
                bad=deepcopy(w);next(q for q in bad['public_history'] if q.get('primary_occurrence_cue_ref')==basis['receiving_care']['own_sign_ref'])['outcome']='UNRELATED';self.assertFalse(historical_form_standing(materialize(a,bad),f))
                changed=deepcopy(a);changed['forms'][f['id']]['scope']['counterpart']='another';self.assertTrue(historical_form_standing(materialize(changed,w),changed['forms'][f['id']]));self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(changed,w),actor_access(changed,w)).recruited})
                absent=deepcopy(w);absent['positions']['b']='workshop';self.assertTrue(historical_form_standing(materialize(a,absent),f));self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,absent),actor_access(a,absent)).recruited})
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);r.close()
