"""Actual independently settled responsive vocal act, passively received."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from modern_generation_port_r28 import exercised_power_candidate

class ReceivedVocalContribution(unittest.TestCase):
    def arm(self,db,mode):
        s={'phase':'origin'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':None}
            aid=p['actor']['id'];phase=s['phase']
            if task=='actor_attempt':
                if aid=='singer' and p.get('requesting_actor')=='leader':return {'task':task,'action':'WAIT' if mode=='withheld' else 'SING'}
                if aid!='child':return {'task':task,'action':'WAIT'}
                op='PRACTICE' if phase in ('origin','exercise') else 'ORIENT'
                if phase=='later' and not any('received-song' in q.get('basis',[]) for q in p['options'] if q['action']==op):return {'task':task,'action':'WAIT'}
                if phase in ('exercise','later'):
                    fid='body-play' if phase=='exercise' else 'received-song'
                    rows=[(o,q) for o in p['practical_options'] if o['operation']==op for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']==fid]
                    self.assertEqual(len(rows),1);o,q=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                return {'task':task,'action':op}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid=='singer' and phase=='song_origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_sing' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'song-practice','kind':'PRACTICE','content':'Singing again.','access':'tacit','cues':['sing'],'enables':['SING'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'body-play','kind':'PRACTICE','content':'Moving here.','access':'tacit','cues':['practice'],'enables':['PRACTICE'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if aid=='child' and phase=='receive':
                q,=[q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='body-play' and q.get('actual_use_occurrence_ref')]
                rows=[o for o in q.get('available_intervening_other_activities',[]) if o['personal_receipt']['receipt']['source_actor']=='singer' and o['personal_receipt']['receipt']['sign_kind']=='performed_sing' and o['personal_receipt']['receipt']['sign_ref']==s.get('response_ref')]
                self.assertEqual(len(rows),int(mode!='withheld'),q.get('available_intervening_other_activities'))
                if rows and mode=='accept':
                    sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_orient' and q.get('source_actor')==aid)
                    v={'form':{'id':'received-song','kind':'PRACTICE','content':'Turning toward a sound in this company.','access':'tacit','cues':['orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'receiving_signs':[{'id':sign['id']}],'additional_ingredient_matches':[],'intervening_other_activity_ref':rows[0]['id']}
                    c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            child=newborn('child','Synthetic child');child['age_days']=180;child['body'].update(motor=.45,sensor=.85,rest=.95,nutrition=.95)
            r.ledger.initialize(blank_world(),[child,adult('leader','Leader','home'),adult('singer','Singer','home')])
            for phase in ('origin','exercise'):
                s['phase']=phase;self.assertEqual(r.step('child')['status'],'PERFORMED')
            s['phase']='song_origin';self.assertEqual(r.step('singer',requested_action='SING')['status'],'PERFORMED')
            s['phase']='sing';z=r.step('leader',requested_action='SING',target='singer');self.assertEqual(z['status'],'PARTIAL' if mode=='withheld' else 'PERFORMED')
            s['response_ref']=next((q['id'] for q in r.ledger.world()[1]['cues'] if q.get('clock')==r.ledger.world()[1]['clock'] and q.get('source_actor')=='singer' and 'independent_coactor_contribution' in q.get('tags',[])),None)
            s['phase']='receive';self.assertEqual(r.step('child')['status'],'PERFORMED');a=r.ledger.actor('child')[1];w=r.ledger.world()[1];self.assertEqual('received-song' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['received-song'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));o=f['historical_formation']['exact_composition_world_receipts']['intervening_other_activity'];ref=o['personal_receipt']['receipt']['sign_ref'];self.assertIn('independent_vocal_contribution_digest',o['objective_witness_analytic_only'])
                for kind in ('link','relation','cue','personal'):
                    wc=deepcopy(w);ac=deepcopy(a)
                    if kind=='link':next(q for q in wc['public_history'] if ref in q.get('coactor_contribution_cue_refs',[]))['coactor_contribution_cue_refs']=[]
                    elif kind=='relation':wc['relations']['rel:leader:singer']['history']=[]
                    elif kind=='cue':wc['cues']=[q for q in wc['cues'] if q['id']!=ref]
                    else:ac['evidence_paths']=[q for q in ac['evidence_paths'] if q['event']!=o['personal_receipt']['receipt']['event_ref']]
                    self.assertFalse(historical_form_standing(world_qualified_formation_view(wc,ac),f),kind)
                    self.assertTrue(historical_form_standing(world_qualified_formation_view(wc,ac),ac['forms']['body-play']))
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['phase']='later';self.assertEqual(r.step('child')['attempt'],'ORIENT' if mode=='accept' else 'WAIT');self.assertFalse(r.ledger.actor('child')[1]['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()
    def test_actual_response_or_nonparticipation(self):
        for mode in ('accept','decline','withheld'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
