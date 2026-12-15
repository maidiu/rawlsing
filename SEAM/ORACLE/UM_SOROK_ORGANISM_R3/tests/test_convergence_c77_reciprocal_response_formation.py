"""One independently settled vocal encounter, two distinct developmental lives."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from modern_generation_port_r28 import exercised_power_candidate

class ReciprocalResponseFormation(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'anchor'};names={'child':'child-practice','mother':'mother-attention'};new={'child':'child-response-attention','mother':'mother-response-rest'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase'];origin_op='PRACTICE' if aid=='child' else 'ORIENT';receiving_op='ORIENT' if aid=='child' else 'REST'
            if task=='actor_attempt':
                if phase=='anchor':return {'task':task,'action':'SIGNAL'}
                if phase=='call':
                    if aid=='mother':return {'task':task,'action':'WAIT' if mode=='withheld' else 'SPEAK'}
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']=='mother'];return {'task':task,'practical_option_id':q['option_id']}
                if phase=='origin':return {'task':task,'action':origin_op}
                if phase=='receive':return {'task':task,'action':receiving_op}
                fid=names[aid] if phase=='exercise' else new[aid];op=origin_op if phase=='exercise' else receiving_op
                if phase=='later' and not any(fid in q.get('basis',[]) for q in p['options'] if q['action']==op):return {'task':task,'action':'WAIT'}
                rows=[(o,q) for o in p['practical_options'] if o['operation']==op for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']==fid];self.assertEqual(len(rows),1,(aid,phase,rows));o,q=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if phase=='origin' and e.get('own_action')==origin_op:
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_'+origin_op.lower() and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':names[aid],'kind':'PRACTICE','content':'Own bodily activity.','access':'tacit','cues':[origin_op.lower()],'enables':[origin_op],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if phase=='receive' and e.get('own_action')==receiving_op:
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']==names[aid] and q.get('actual_use_occurrence_ref')]
                mark='participated_vocal_response' if aid=='child' else 'participated_vocal_initiation';rows=[o for o in q.get('available_intervening_other_activities',[]) if o['personal_receipt']['receipt'].get(mark)];self.assertEqual(len(rows),int(mode!='withheld'),(aid,q.get('available_intervening_other_activities')))
                if rows and mode!=aid+'_declines':
                    sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_'+receiving_op.lower() and q.get('source_actor')==aid)
                    presence=next(q for q in e['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')!=aid)
                    v={'form':{'id':new[aid],'kind':'PRACTICE','content':'Turning toward the sound after my call.' if aid=='child' else 'Pausing after that particular exchange.','access':'tacit','cues':[presence['source_actor']],'enables':[receiving_op],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']},{'id':presence['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':rows[0]['id']}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            m=adult('mother','Mother');m['projects']=[{'id':'vocal:mother','object':'vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            r.ledger.initialize(blank_world(),[newborn('child','Synthetic child'),m]);self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];ref=next(q['id'] for q in a['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'));clock=r.ledger.world()[1]['clock'];source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','start_clock':clock,'end_clock':clock+180,'max_hours_per_active_day':1,'description':'bounded bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref'];r.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','source_ref':source,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
            for aid in ('child','mother'):
                for phase in ('origin','exercise'):
                    s['phase']=phase;self.assertEqual(r.step(aid)['status'],'PERFORMED')
            s['phase']='call';z=r.step('child');self.assertEqual(z['status'],'PARTIAL' if mode=='withheld' else 'PERFORMED')
            # Each has their own later receiving activity, no forced coformation.
            for aid in ('child','mother'):
                s['phase']='receive';self.assertEqual(r.step(aid)['status'],'PERFORMED')
            w=r.ledger.world()[1];actors={aid:r.ledger.actor(aid)[1] for aid in names};receipts={}
            for aid,a in actors.items():
                expected=mode not in ('withheld',aid+'_declines');self.assertEqual(new[aid] in a['forms'],expected)
                if expected:
                    f=a['forms'][new[aid]];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));o=f['historical_formation']['exact_composition_world_receipts']['intervening_other_activity'];receipts[aid]=o
                    cut=deepcopy(a);event=o['personal_receipt']['receipt']['event_ref'];cut['participation_history']=[q for q in cut['participation_history'] if q.get('event_ref')!=event];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,cut),f));self.assertTrue(historical_form_standing(world_qualified_formation_view(w,cut),cut['forms'][names[aid]]))
            if mode=='both':
                x,y=receipts['child'],receipts['mother'];self.assertEqual(x['personal_receipt']['receipt']['event_ref'],y['personal_receipt']['receipt']['event_ref']);self.assertNotEqual(x['personal_receipt']['receipt']['experience_ref'],y['personal_receipt']['receipt']['experience_ref']);self.assertEqual(x['objective_witness_analytic_only']['independent_vocal_contribution_digest'],y['objective_witness_analytic_only']['independent_vocal_contribution_digest'])
                cut=deepcopy(w);cut['relations']['rel:child:mother']['history']=[]
                for aid,a in actors.items():self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),a['forms'][new[aid]]));self.assertTrue(historical_form_standing(world_qualified_formation_view(cut,a),a['forms'][names[aid]]))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later'
            for aid,op in [('child','ORIENT'),('mother','REST')]:self.assertEqual(r.step(aid)['attempt'],op if mode not in ('withheld',aid+'_declines') else 'WAIT')
            self.assertFalse(r.ledger.actor('child')[1]['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_two_independent_formations_from_one_actual_exchange(self):
        for mode in ('both','child_declines','mother_declines','withheld'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
