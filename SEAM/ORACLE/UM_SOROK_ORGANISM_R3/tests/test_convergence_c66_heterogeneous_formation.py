"""Sourcewise M1 JOB23 receiving on the C65 exact-world composition owner.
Controlled fictional callbacks; not live inference or an empirical claim.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from modern_generation_port_r28 import exercised_power_candidate, exercised_power_meaning_check
from um_sorok_organism.historical_formation import historical_form_standing, world_qualified_formation_view, qualified_exercised_occurrence, _exact_composition_prior_accounted, project_free_formation_source_rows
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService

KIND='EXERCISED_FORM_CONTINUATION'

def proposal(sign, powers):
    return {'form':{'id':'care-rest-compound','kind':'TENSION','content':'The care that came before gives rest its weight.','cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']},'tendencies':[{'action':'REST','polarity':'APPROACH'},{'action':'REST','polarity':'WITHHOLD'}]},'receiving_signs':[{'id':sign}], 'additional_power_matches':powers}

class HeterogeneousBinding(unittest.TestCase):
    def test_distinct_owner_rows(self):
        q={'source_form_ref':'form','prior_episode_ref':'ep-form','exercised_operation':'CARE','optional_historical_ingredient_not_current_permission_or_self_account':True,'actual_use_ref':'use','actual_use_occurrence_ref':'occ','actual_receiving_occurrence_ref':'receiving'}
        p={'actor':{'id':'a'},'evidence_path':{'event':'now'},'experience':{'actor':'a','status':'PERFORMED','participated':True,'ref':'ex','clock':9,'location':'home','own_action':'REST','own_practical_selection':{'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[]},'perceived_cues':[{'id':'sign','kind':'performed_rest','source_actor':'a'}]},'historically_exercised_formation_sources':[q]}
        matches=[]
        for key,name in [('affect','EXERCISED_AFFECT_FORMATION'),('coregulation','EXERCISED_COREGULATION_FORMATION'),('cultural_inquiry','EXERCISED_CULTURAL_INQUIRY_FORMATION')]:
            p['historically_exercised_'+key+'_sources']=[{'id':key,'episode_ref':'ep-'+key,'actor':'a','as_of_clock':9,'location':'home','event_ref':'event-'+key}]
            matches.append({'kind':name,'source_ref':key,'prior_episode_ref':'ep-'+key})
        v=proposal('sign',matches);exercised_power_meaning_check(KIND,v)
        b=exercised_power_candidate(KIND,q,v,p)['formation_basis']
        self.assertEqual(b['exercised_formation_use_refs'],['use']);self.assertEqual(b['prior_episode_refs'],['ep-form','ep-affect','ep-coregulation','ep-cultural_inquiry'])
        for key in ('affect','coregulation','cultural_inquiry'):
            self.assertEqual(b['exercised_'+key+'_source_ref'],key)
            for field,value in [('actor','other'),('as_of_clock',8),('location','elsewhere'),('event_ref','now'),('episode_ref','wrong')]:
                bad=deepcopy(p);bad['historically_exercised_'+key+'_sources'][0][field]=value
                self.assertIsNone(exercised_power_candidate(KIND,q,v,bad))
        bad=deepcopy(p);bad['historically_exercised_affect_sources'][0]['episode_ref']='ep-form';vv=deepcopy(v);vv['additional_power_matches'][0]['prior_episode_ref']='ep-form'
        self.assertIsNone(exercised_power_candidate(KIND,q,vv,bad))
        bad=deepcopy(v);bad['additional_power_matches'].append(matches[0]);self.assertIsNone(exercised_power_candidate(KIND,q,bad,p))

    def test_material_concern_is_distinct_from_heterogeneous_owners(self):
        q={'source_form_ref':'form','prior_episode_ref':'ep-form','exercised_operation':'CARE','optional_historical_ingredient_not_current_permission_or_self_account':True,'actual_use_ref':'use','actual_use_occurrence_ref':'occ','actual_receiving_occurrence_ref':'receiving'}
        p={'actor':{'id':'a'},'evidence_path':{'event':'now'},'experience':{'actor':'a','status':'PERFORMED','participated':True,'ref':'ex','clock':9,'location':'home','own_action':'REST','own_practical_selection':{'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[]},'perceived_cues':[{'id':'sign','kind':'performed_rest','source_actor':'a'}]},'historically_exercised_formation_sources':[q]}
        matches=[]
        for key,name in [('affect','EXERCISED_AFFECT_FORMATION'),('coregulation','EXERCISED_COREGULATION_FORMATION'),('cultural_inquiry','EXERCISED_CULTURAL_INQUIRY_FORMATION')]:
            p['historically_exercised_'+key+'_sources']=[{'id':key,'episode_ref':'ep-'+key,'actor':'a','as_of_clock':9,'location':'home','event_ref':'event-'+key}]
            matches.append({'kind':name,'source_ref':key,'prior_episode_ref':'ep-'+key})
        p['historically_exercised_material_concern_sources']=[{'id':'material','source_investment_ref':'investment','source_material_object_ref':'tile','orientation':'SUSTAIN','prior_episode_ref':'ep-material','source_operation':'TURN_OBJECT','source_location':'home','receiving_operation':'REST','receiving_location':'home','current_sign_refs':['sign'],'not_transferred_skill_or_inferred_motive':True}]
        v=proposal('sign',matches);v['additional_material_concern_match']={'source_ref':'material','prior_episode_ref':'ep-material'}
        exercised_power_meaning_check(KIND,v);b=exercised_power_candidate(KIND,q,v,p)['formation_basis']
        self.assertEqual(set(b['prior_episode_refs']),{'ep-form','ep-affect','ep-coregulation','ep-cultural_inquiry','ep-material'});self.assertEqual(b['exercised_material_concern_ref'],'material')
        for ep in ('ep-form','ep-affect','ep-coregulation','ep-cultural_inquiry'):
            bad=deepcopy(p);bad['historically_exercised_material_concern_sources'][0]['prior_episode_ref']=ep
            vv=deepcopy(v);vv['additional_material_concern_match']['prior_episode_ref']=ep
            self.assertIsNone(exercised_power_candidate(KIND,q,vv,bad))
        for key,val in [('current_sign_refs',['foreign']),('receiving_operation','WAIT'),('receiving_location','elsewhere'),('source_operation','REST')]:
            bad=deepcopy(p);bad['historically_exercised_material_concern_sources'][0][key]=val
            self.assertIsNone(exercised_power_candidate(KIND,q,v,bad))
        bad=deepcopy(v);bad['new_undertaking']={'id':'x','object':'x','motive':'x','means':['REST']}
        self.assertIsNone(exercised_power_candidate(KIND,q,bad,p))

    def test_exact_accounting(self):
        f={'source_form_refs':['form'],'exercised_formation_uses':[{'episode_ref':'f','source_form_ref':'form'}],'exercised_affect_source_ref':'a','exercised_affect_use':{'id':'a','episode_ref':'a-ep'},'prior_episodes':[{'ref':'f'},{'ref':'a-ep'},{'ref':'blocked'}]}
        r={'intervening_block':{'personal_receipt':{'episode_ref':'blocked'}}}
        self.assertTrue(_exact_composition_prior_accounted(f,r))
        for key in ('exercised_affect_source_ref','exercised_affect_use'):
            bad=deepcopy(f);bad.pop(key);self.assertFalse(_exact_composition_prior_accounted(bad,r))
        bad=deepcopy(f);bad['prior_episodes'].append({'ref':'unexplained'});self.assertFalse(_exact_composition_prior_accounted(bad,r))
        bad=deepcopy(f);bad['exercised_affect_use']['episode_ref']='f';self.assertFalse(_exact_composition_prior_accounted(bad,r))

class HeterogeneousLife(unittest.TestCase):
    def test_native_affect_and_form(self):
        for mode in ('admit','decline'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)
    def arm(self,db,mode):
        s={'phase':'first'}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            phase=s['phase'];aid=p['actor']['id']
            if task=='actor_attempt':
                if aid!='worker':return {'task':task,'action':'WAIT'}
                if phase=='first':return {'task':task,'action':'CARE','project_ids':['duty','recovery']}
                if phase in ('exercise','care'):op,pid='CARE','recovery'
                elif phase=='form-exercise':op,pid='REST','sustain_recovery'
                elif phase in ('receive','compound','later'):op,pid='REST',None
                else:return {'task':task,'action':'WAIT'}
                q,=[q for q in p['practical_options'] if q.get('project_id')==pid and q['operation']==op]
                if phase=='later':
                    rows=[(j,f) for j,f in enumerate(q.get('historical_form_exercise_choices',[])) if f['source_form_ref']=='care-rest-compound']
                    self.assertEqual(bool(rows),mode=='admit')
                    if not rows:return {'task':task,'action':'WAIT'}
                    return expand_actor_attempt_selection(p,{'task':task,'selection':{'roster':'practical_options','index':p['practical_options'].index(q),'exercise_index':rows[0][0]}})
                return {'task':task,'practical_option_id':q['option_id']}
            self.assertEqual(task,'development')
            if aid!='worker':return {'task':task,'candidates':[]}
            cs=[]
            if phase=='appraise':
                cs=[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_DISAPPOINTED' if q['expectation_ref']==s['origins']['duty'] else 'ACTOR_INTERPRETS_SUPPORTED'} for q in p['historically_possible_delayed_appraisals'] if q['expectation_ref'] in s['origins'].values()];self.assertEqual(len(cs),2)
            if phase in ('first-affect','higher'):
                q,=[q for q in p['historically_possible_activity_affects'] if q['project_ref']==('duty' if phase=='first-affect' else 'recovery') and q['object_affect_ref']==(None if phase=='first-affect' else s['parent'])]
                cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'differentiated unease','personal_sense':'Closeness and nourishment can pull differently.','course_orientation':'APPROACH' if phase=='first-affect' else 'WITHHOLD'}]
            if phase=='receive':
                e=p['experience'];q=p['historically_exercised_affect_sources'][0];sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_rest' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id']},'form':{'id':'sustain-recovery','kind':'MEDIATOR','content':'Rest has its own place.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'new_undertaking':{'id':'sustain_recovery','object':'restorative interval','motive':'recover','means':['REST'],'priority':.9}}]
            if phase=='compound':
                e=p['experience'];q=next(q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='sustain-recovery' and q.get('actual_use_occurrence_ref'));a=p['historically_exercised_affect_sources'][0]
                historical=q['historical_ingredient']['acquisition_apprehension_ancestry']['sources']
                meaning=next(x for x in historical if x['source_kind']=='EXERCISED_ACTIVITY_AFFECT')
                self.assertEqual(meaning['constituted_affect']['personal_sense'],'Closeness and nourishment can pull differently.')
                self.assertEqual(meaning['constituted_affect']['course_orientation'],'WITHHOLD')
                self.assertEqual(meaning['operation'],'CARE');self.assertTrue(meaning['not_actor_self_account_or_other_motive'])
                self.assertNotEqual(q['prior_episode_ref'],a['episode_ref']);s.update(form_offer=q,affect_offer=a)
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_rest' and q.get('source_actor')==aid)
                v=proposal(sign['id'],[{'kind':'EXERCISED_AFFECT_FORMATION','source_ref':a['id'],'prior_episode_ref':a['episode_ref']}]);exercised_power_meaning_check(KIND,v)
                c=exercised_power_candidate(KIND,q,v,p);self.assertIsNotNone(c)
                if mode=='admit':cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        def a():return r.ledger.actor('worker')[1]
        try:
            worker=adult('worker','Mara');worker['projects']=[{'id':'duty','object':'keep child nourished','addressed_party_ref':'child','means':['CARE','FEED'],'status':'active','expected_difference':{'feature':'availability','direction':'PRESERVE','sign_tags':['wait']}},{'id':'recovery','object':'sustain closeness with child','addressed_party_ref':'child','means':['CARE'],'status':'active','expected_difference':{'feature':'room for myself','direction':'MORE','sign_tags':['wait']}}]
            w=blank_world();w['sites']['home']['food']=1;r.ledger.initialize(w,[worker,newborn('child','Child')]);self.assertEqual(r.step('worker')['status'],'PERFORMED')
            s['phase']='quiet';r.step('worker',requested_action='CARE',target='child');s['origins']={e['project_id']:e['id'] for e in a()['expectations']};r.step('worker')
            for phase in ('appraise','first-affect'):
                s['phase']=phase;r.step('worker')
            s['parent']=next(e['affective_organizations'][0]['id'] for e in a()['expectations'] if e['project_id']=='duty')
            for phase in ('quiet','higher','exercise','receive','form-exercise','care','compound'):
                s['phase']=phase;self.assertEqual(r.step('worker')['status'],'PERFORMED',phase)
            actor=a();world=r.ledger.world()[1];self.assertEqual('care-rest-compound' in actor['forms'],mode=='admit')
            if mode=='admit':
                f=actor['forms']['care-rest-compound'];b=f['historical_formation'];self.assertEqual(b['exercised_affect_use'],s['affect_offer']);self.assertTrue(historical_form_standing(world_qualified_formation_view(world,actor),f))
                cut=deepcopy(actor);cf=cut['forms']['care-rest-compound'];cf['historical_formation'].pop('exercised_affect_use');self.assertFalse(historical_form_standing(cut,cf));self.assertTrue(historical_form_standing(cut,cut['forms']['sustain-recovery']))
                cut=deepcopy(actor);cf=cut['forms']['care-rest-compound'];cf['historical_formation'].pop('exercised_affect_use');cf['historical_formation'].pop('exercised_affect_source_ref');self.assertFalse(historical_form_standing(cut,cf))
                use,=b['exercised_formation_uses'];occ=qualified_exercised_occurrence(world,actor,use);self.assertIsNotNone(occ);cut=deepcopy(world);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=occ['own_sign_ref']];self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,actor),f))
            cold=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual(cold.ledger.actors(),r.ledger.actors());self.assertEqual(cold.ledger.world(),r.ledger.world());self.assertTrue(cold.verify()['valid'])
                s['phase']='later';z=cold.step('worker');self.assertEqual(z['attempt'],'REST' if mode=='admit' else 'WAIT');self.assertTrue(cold.verify()['valid'])
                if mode=='admit':
                    aa=cold.ledger.actor('worker')[1];ww=cold.ledger.world()[1];uses=project_free_formation_source_rows(aa,aa['forms']['care-rest-compound'],'home',ww['clock']+1);self.assertEqual(len(uses),1);self.assertIsNotNone(qualified_exercised_occurrence(ww,aa,uses[0]))
            finally:cold.close()
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
