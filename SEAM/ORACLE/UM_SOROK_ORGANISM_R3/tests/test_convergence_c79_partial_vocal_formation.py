"""Selected successful and unfinished addressed activity as distinct historical ingredients."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from modern_generation_port_r28 import exercised_power_candidate


class PartialVocalFormation(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'anchor'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid!='child':return {'task':task,'action':'WAIT' if mode!='answered' and phase=='partial' else 'SPEAK' if p.get('requesting_actor')=='child' else 'WAIT'}
                if phase=='anchor':return {'task':task,'action':'SIGNAL'}
                if phase in ('origin','exercise','partial'):
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']=='mother']
                    out={'task':task,'practical_option_id':q['option_id']}
                    if phase in ('exercise','partial'):
                        x,=[x for x in q.get('historical_form_exercise_choices',[]) if x['source_form_ref']=='call-practice'];self.assertEqual(x['addressed_vocal_binding']['addressed_party_ref'],'mother')
                        for alt in p['practical_options']:
                            if alt['operation']=='SIGNAL' and alt['world_request']['addressed_party_ref'] not in (None,'mother'):
                                self.assertFalse(any(y['source_form_ref']=='call-practice' for y in alt.get('historical_form_exercise_choices',[])))
                        if not (mode=='omit' and phase=='partial'):out['historical_form_exercise_ref']=x['id']
                    return out
                if phase=='later':
                    rows=[(o,x) for o in p['practical_options'] if o['operation']=='ORIENT' for x in o.get('historical_form_exercise_choices',[]) if x['source_form_ref']=='after-call-attention'];self.assertEqual(len(rows),int(mode=='accept'))
                    if rows:
                        o,x=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':x['id']}
                    return {'task':task,'action':'WAIT'}
                return {'task':task,'action':'ORIENT' if phase=='receive' else 'REST'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='child' and phase=='origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_signal' and q.get('source_actor')==aid)
                mother=next(q for q in e['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')=='mother')
                cs=[{'kind':'ADD_FORM','form':{'id':'call-practice','kind':'PRACTICE','content':'Calling toward this familiar person.','access':'tacit','cues':['mother'],'enables':['SIGNAL'],'scope':{'locations':['home'],'counterpart':'mother'}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id'],mother['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='receive':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='call-practice' and q.get('actual_use_occurrence_ref')];self.assertEqual(len(rows),1)
                if rows:
                    q=rows[0];v=q['historical_ingredient']['addressed_vocal_exercise_as_received'];self.assertEqual(v['addressed_party_ref'],'mother');self.assertEqual(v['received_response_kind'],'performed_speak');self.assertEqual(v['modality'],'auditory');self.assertNotIn('digest',str(v))
                    partials=q.get('available_intervening_partials',[]);self.assertEqual(len(partials),int(mode in ('accept','decline','forge')),partials)
                    if partials:
                        local=partials[0]['personal_receipt'];self.assertEqual(local['own_status'],'PARTIAL');self.assertEqual(local['addressed_party_ref'],'mother');self.assertNotIn('digest',str(local));self.assertNotIn('outcome',str(local));self.assertFalse(q.get('available_intervening_blocks'))
                    if partials and mode!='decline':
                        sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_orient' and q.get('source_actor')==aid);mother=next(q for q in e['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')=='mother')
                        v={'form':{'id':'after-call-attention','kind':'PRACTICE','content':'Turning toward this familiar person after a completed and unfinished exchange.','access':'tacit','cues':['mother'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']},{'id':mother['id']}],'additional_ingredient_matches':[],'intervening_partial_ref':partials[0]['id']}
                        c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                        if mode=='forge':c['formation_basis']['exact_intervening_partial_ref']='invented'
                        cs=[c]
            if aid=='child' and phase=='further' and mode=='accept':
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='after-call-attention' and q.get('actual_use_occurrence_ref')]
                x=next(x for x in q['historical_ingredient']['acquisition_apprehension_ancestry']['sources'] if x['source_kind']=='ACTUALLY_EXERCISED_ADDRESSED_VOCAL_ACTIVITY')
                self.assertEqual(x['addressed_vocal_exercise_as_received']['addressed_party_ref'],'mother');self.assertNotIn('digest',str(x));y=next(y for y in q['historical_ingredient']['acquisition_apprehension_ancestry']['sources'] if 'own_unfinished_addressed_activity' in y);self.assertEqual(y['own_unfinished_addressed_activity']['own_status'],'PARTIAL');self.assertEqual(y['own_unfinished_addressed_activity']['addressed_party_ref'],'mother')
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_rest' and q.get('source_actor')==aid)
                v={'form':{'id':'after-call-rest','kind':'PRACTICE','content':'Pausing after calling and turning toward the reply.','access':'tacit','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[]}
                c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            m=adult('mother','Mother');m['projects']=[{'id':'vocal:mother','object':'vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            r.ledger.initialize(blank_world(),[newborn('child','Synthetic child'),m,adult('other','Other')]);self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];ref=next(q['id'] for q in a['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'));clock=r.ledger.world()[1]['clock'];source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','start_clock':clock,'end_clock':clock+180,'max_hours_per_active_day':1,'description':'bounded bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref'];r.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','source_ref':source,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
            s['phase']='origin';self.assertEqual(r.step('child')['status'],'PERFORMED');s['phase']='exercise';self.assertEqual(r.step('child')['status'],'PERFORMED');s['phase']='partial';self.assertEqual(r.step('child')['status'],'PERFORMED' if mode=='answered' else 'PARTIAL');s['phase']='receive'
            if mode=='forge':
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(ValueError,'EXACT_COMPOSITION_WORLD_OCCURRENCES'):r.step('child')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap);return
            self.assertEqual(r.step('child')['status'],'PERFORMED')
            a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('after-call-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['after-call-attention'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));b=f['historical_formation']['exact_composition_world_receipts'];o=b['sources']['call-practice'];self.assertIn('addressed_vocal_occurrence',o)
                part=b['intervening_partial']['personal_receipt'];self.assertEqual(part['own_status'],'PARTIAL');self.assertIn(part['episode_ref'],[q['ref'] for q in f['historical_formation']['prior_episodes']]);self.assertNotIn('intervening_block',b)
                cut=deepcopy(w);event=next(q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')==part['own_sign_ref']);event['status']='PERFORMED';self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                for field in ('lived_genesis_episodes','evidence_paths','participation_history'):
                    ac=deepcopy(a);ac[field]=[q for q in ac[field] if q.get('event_ref',q.get('event'))!=part['event_ref']];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,ac),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(w,ac),ac['forms']['call-practice']))
                ep=next(q for q in f['historical_formation']['exercised_formation_uses'] if q['source_form_ref']=='call-practice');event=ep['event_ref'];receipt=ep['addressed_vocal_receipt'];reply=receipt['personal_response']['receipt']['sign_ref'];clock=o['occurrence_clock']
                for key in ('participation_history','evidence_paths'):
                    ac=deepcopy(a);ac[key]=[q for q in ac[key] if q.get('event_ref',q.get('event'))!=event];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,ac),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(w,ac),ac['forms']['call-practice']))
                cut=deepcopy(w);cut['cues']=[q for q in cut['cues'] if q['id']!=reply];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                cut=deepcopy(w);cut['relations']['rel:child:mother']['history']=[q for q in cut['relations']['rel:child:mother']['history'] if q['clock']!=clock-1];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                ac=deepcopy(a);ac['practice_exposures']=[q for q in ac['practice_exposures'] if q['id']!=receipt['binding']['ordinary_vocal_basis_ref']];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,ac),f))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';self.assertEqual(r.step('child')['attempt'],'ORIENT' if mode=='accept' else 'WAIT');s['phase']='further';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('after-call-rest' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['after-call-rest'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                cut=deepcopy(w);cut['relations']['rel:child:mother']['history']=[q for q in cut['relations']['rel:child:mother']['history'] if q['clock']!=clock-1];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms']['call-practice']))
                cut=deepcopy(w);event=next(q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')==part['own_sign_ref']);event['status']='PERFORMED';self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_success_and_partial_are_distinct_ingredients(self):
        for mode in ('accept','omit','answered','decline','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
