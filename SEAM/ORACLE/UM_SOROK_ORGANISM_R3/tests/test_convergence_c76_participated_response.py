"""Own selected child signal, actual independently received reply, later form."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from modern_generation_port_r28 import exercised_power_candidate

class ParticipatedResponse(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'anchor'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid=='mother':return {'task':task,'action':('WAIT' if mode=='withheld' else 'SPEAK') if p.get('requesting_actor')=='child' else 'WAIT'}
                if phase=='anchor':return {'task':task,'action':'SIGNAL'}
                if phase=='call':
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']=='mother'];return {'task':task,'practical_option_id':q['option_id']}
                op='PRACTICE' if phase in ('origin','exercise') else 'REST' if phase=='further' else 'ORIENT'
                if phase=='later' and not any('response-informed-attention' in q.get('basis',[]) for q in p['options'] if q['action']==op):return {'task':task,'action':'WAIT'}
                if phase in ('exercise','later'):
                    fid='body-play' if phase=='exercise' else 'response-informed-attention'
                    rows=[(o,q) for o in p['practical_options'] if o['operation']==op for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']==fid];self.assertEqual(len(rows),1);o,q=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                return {'task':task,'action':op}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='child' and phase=='origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'body-play','kind':'PRACTICE','content':'Moving here.','access':'tacit','cues':['practice'],'enables':['PRACTICE'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='receive':
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='body-play' and q.get('actual_use_occurrence_ref')]
                rows=[o for o in q.get('available_intervening_other_activities',[]) if o['personal_receipt']['receipt'].get('participated_vocal_response')];self.assertEqual(len(rows),int(mode!='withheld'),q.get('available_intervening_other_activities'))
                if rows and mode=='accept':
                    sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_orient' and q.get('source_actor')==aid)
                    v={'form':{'id':'response-informed-attention','kind':'PRACTICE','content':'Turning toward this sound after my own call.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':rows[0]['id']}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            if aid=='child' and phase=='further' and mode=='accept':
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='response-informed-attention' and q.get('actual_use_occurrence_ref')]
                row=next(x for x in q['historical_ingredient']['acquisition_apprehension_ancestry']['sources'] if x['source_kind']=='EXERCISED_COMPOSITION_WITH_INTERVENING_HISTORY')['other_activity_as_received'];self.assertEqual(row['own_addressed_activity']['own_operation'],'SIGNAL');self.assertEqual(row['own_addressed_activity']['selected_addressed_party_ref'],'mother');self.assertNotIn('own_participation_digest',str(row))
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_rest' and q.get('source_actor')==aid)
                v={'form':{'id':'response-informed-rest','kind':'PRACTICE','content':'Pausing after turning toward this sound.','access':'tacit','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            m=adult('mother','Mother');m['projects']=[{'id':'vocal:mother','object':'vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            r.ledger.initialize(blank_world(),[newborn('child','Synthetic child'),m]);self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];ref=next(q['id'] for q in a['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'));clock=r.ledger.world()[1]['clock'];source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','start_clock':clock,'end_clock':clock+180,'max_hours_per_active_day':1,'description':'bounded bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref'];r.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','source_ref':source,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
            for phase in ('origin','exercise'):
                s['phase']=phase;self.assertEqual(r.step('child')['status'],'PERFORMED')
            s['phase']='call';z=r.step('child');self.assertEqual(z['status'],'PARTIAL' if mode=='withheld' else 'PERFORMED')
            s['phase']='receive';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('response-informed-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['response-informed-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));o=f['historical_formation']['exact_composition_world_receipts']['intervening_other_activity'];receipt=o['personal_receipt']['receipt'];self.assertEqual(receipt['source_actor'],'mother');self.assertEqual(receipt['participated_vocal_response']['own_operation'],'SIGNAL');self.assertIn('independent_vocal_contribution_digest',o['objective_witness_analytic_only'])
                for key in ('evidence_paths','participation_history','lived_genesis_episodes'):
                    ac=deepcopy(a);ac[key]=[q for q in ac[key] if q.get('event_ref',q.get('event'))!=receipt['event_ref']];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,ac),f),key);self.assertTrue(historical_form_standing(world_qualified_formation_view(w,ac),ac['forms']['body-play']))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';self.assertEqual(r.step('child')['attempt'],'ORIENT' if mode=='accept' else 'WAIT');s['phase']='further';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('response-informed-rest' in a['forms'],mode=='accept')
            if mode=='accept':
                wc=deepcopy(w);wc['relations']['rel:child:mother']['history']=[];self.assertFalse(historical_form_standing(world_qualified_formation_view(wc,a),a['forms']['response-informed-rest']));self.assertTrue(historical_form_standing(world_qualified_formation_view(wc,a),a['forms']['body-play']))
            self.assertFalse(a['projects']);self.assertEqual(a['body']['language'],0);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_own_addressed_action_response_or_nonparticipation(self):
        for mode in ('accept','decline','withheld'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
