"""Separate actual caregiver period and child-owned later call significance."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,require_regulation_admission_sources
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition

class ContrastedCall(unittest.TestCase):
    def test_contrasted_calls_enter_new_own_practice(self):
        for mode in ('join','decline','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                state={'stage':'train','count':0,'second':False}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    aid=p['actor']['id'];stage=state['stage']
                    if task=='prospective_course_election':
                        q,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        return {'task':task,'selected_option_ids':[] if mode=='abstain' else [q['option']['option_id']]}
                    if task=='actor_attempt':
                        if aid=='mother' and stage=='train':
                            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='mother' and stage=='call' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'CARE' if state['second'] else 'WAIT'}
                        if aid=='nadia' and stage=='call':
                            q,=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                            self.assertEqual(q['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION' if state['second'] else 'WITHHOLD')
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='nadia' and stage=='receiving':return {'task':task,'action':'PRACTICE'}
                        if aid=='nadia' and stage=='exercise':
                            o,q=next((o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']=='supported_own_play' and o['operation']=='PRACTICE')
                            return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                        if aid=='nadia' and stage=='attend':return {'task':task,'action':'ORIENT'}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if aid=='mother' and stage=='train':
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for q in rows]}
                    if aid!='nadia':return {'task':task,'candidates':[]}
                    if stage=='acquire':return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                    if stage=='receiving':
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_exercised_coregulation_sources'
                        i,q=next((i,q) for i,q in enumerate(p[field]) if q.get('contrasted_particular_call_sources'))
                        state['join']=deepcopy(q)
                        self.assertEqual(len(q['contrasted_particular_call_sources']),2)
                        self.assertTrue(any(x.get('particular_unfinished_call') for x in p[field]))
                        if mode=='decline':return {'task':task,'candidates':[]}
                        out=expand_development_decisions(p,{'task':task,'decisions':[{'offer':field,'index':i,'construct':'EXERCISED_COREGULATION_FORMATION','augment':{'form':{'id':'supported_own_play','kind':'MEDIATOR','content':'Movement can matter in its own right.','cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_practice','source_actor':'nadia'}]}}]})
                        if mode=='forge':out['candidates'][0]['formation_basis']['source_form_refs'].pop()
                        return out
                    if stage=='attend':
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_exercised_formation_sources'
                        i,q=next((i,q) for i,q in enumerate(p[field]) if q.get('source_form_ref')=='supported_own_play' and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE')
                        state['exercise']=deepcopy(q)
                        return expand_development_decisions(p,{'task':task,'decisions':[{'offer':field,'index':i,'construct':'EXERCISED_FORM_CONTINUATION','augment':{'form':{'id':'own_attention','kind':'PRACTICE','content':'Turning to what is here.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_orient','source_actor':'nadia'}]}}]})
                    kind='RECEIVED_PARTICULAR_CARE'  if stage=='train' else ('PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT' if state['second'] else 'PARTICULAR_CALL_NONRESPONSE_AFFECT')
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage=='train' and state['count']:return {'task':task,'candidates':[]}
                    if stage not in ('train','call'):return {'task':task,'candidates':[]}
                    if stage=='call' and state['second']:rows=[q for q in rows if q['object_affect_ref']==state['first']]
                    q,=rows;state['count']+=1
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular significance','personal_sense':'This relation can matter differently in this experience.','course_orientation':'WITHHOLD' if stage=='train' else 'APPROACH'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY;w['holdings']={'mother':{'food':8.}}
                    m=adult('mother','Mother');m['projects']=[{'id':'care','object':'nourishment','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
                    n=newborn('nadia','Nadia');n['body'].update(comfort=.12,nutrition=.15)
                    r.ledger.initialize(w,[m,n])
                    for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    n0=r.ledger.actor('nadia')[1];root,=[f for f in n0['forms'].values() if f.get('lived_affect')]
                    before=r.ledger.world()[1];state['stage']='period';period=r.background(4,[],electing_actor_ids=['mother'])
                    n=r.ledger.actor('nadia')[1];after=r.ledger.world()[1]
                    self.assertEqual(n['experienced_care_events'],n0['experienced_care_events']);self.assertEqual(after['public_history'],before['public_history'])
                    self.assertFalse(n['co_regulation_orientations'])
                    if mode=='abstain':
                        self.assertFalse(n['undergone_care_periods']);self.assertFalse(after['material_provisioning_periods']);self.assertEqual(after['holdings'],before['holdings'])
                        self.assertTrue(r.verify()['valid']);continue
                    exposure,=n['undergone_care_periods'];self.assertEqual(exposure['historical_exposure_kind'],'MODELED_BODILY_PROVISIONING')
                    self.assertEqual(after['material_provisioning_periods'][-1]['consumed_food_units'],4.)
                    state['stage']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                    o,=r.ledger.actor('nadia')[1]['co_regulation_orientations'];self.assertEqual(o['source_care_period_refs'],[exposure['id']])
                    state['stage']='call'
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL'))
                    n=r.ledger.actor('nadia')[1];f,=[f for f in n['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PARTICULAR_CALL_NONRESPONSE_AFFECT']
                    state.update(second=True,first=f['id'])
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PERFORMED'))
                    n=r.ledger.actor('nadia')[1];g,=[f for f in n['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT']
                    state['stage']='receiving'
                    if mode=='forge':
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaisesRegex(ValueError,'UNNAMED_CONTRASTED_PARTICULAR_CALL_SOURCE'):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    else:
                        x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
                        n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                        if mode=='decline':self.assertNotIn('supported_own_play',n['forms'])
                        else:
                            from um_sorok_organism.historical_formation import historical_form_standing
                            h=n['forms']['supported_own_play'];self.assertEqual(set(h['historical_formation']['source_form_refs']),{f['id'],g['id']})
                            self.assertEqual(h['historical_formation']['exercised_coregulation_use'],state['join'])
                            self.assertTrue(historical_form_standing(materialize(n,w),h))
                            cut=deepcopy(w);cut['material_provisioning_periods']=[]
                            self.assertFalse(historical_form_standing(materialize(n,cut),h))
                            cut=deepcopy(n);del cut['forms'][f['id']]
                            self.assertFalse(historical_form_standing(materialize(cut,w),h))
                            self.assertIn(h['id'],{q['id'] for q in compose(materialize(n,w),actor_access(n,w)).recruited})
                            r.close();r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                            state['stage']='exercise';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                            n=r.ledger.actor('nadia')[1]
                            self.assertEqual(n['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise']['source_form_ref'],h['id'])
                            state['stage']='attend';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                            n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];a=n['forms']['own_attention']
                            self.assertTrue(historical_form_standing(materialize(n,w),a))
                            self.assertEqual(a['historical_formation']['source_form_refs'],[h['id']])
                            cut=deepcopy(w);cut['material_provisioning_periods']=[]
                            self.assertFalse(historical_form_standing(materialize(n,cut),a))
                            self.assertFalse(n['projects']);self.assertFalse(n['self_model'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
