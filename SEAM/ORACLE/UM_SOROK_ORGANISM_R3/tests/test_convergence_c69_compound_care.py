"""C69: separately exercised own form and actual contrasted calls in one formation.
Controlled sourcefree life; C38 owner fixture adapted without changing its source semantics.
"""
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

class CompoundContrastedCall(unittest.TestCase):
    def test_contrasted_calls_and_own_form_enter_further_attention(self):
        for mode in ('join','join_culture_decline','decline','forge'):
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
                        if aid=='nadia' and stage=='independent':
                            q,=[o for o in p['practical_options'] if o['operation']=='PRACTICE' and o.get('project_id') is None]
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='nadia' and stage=='own_exercise':
                            o,q=next((o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']=='own-play' and o['operation']=='PRACTICE')
                            return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                        if aid=='nadia' and stage=='receiving':
                            q,=[o for o in p['practical_options'] if o['operation']=='ORIENT' and o.get('project_id') is None]
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='nadia' and stage=='further':
                            q,=[o for o in p['practical_options'] if o['operation']=='REST' and o.get('project_id') is None]
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='nadia' and stage in ('culture_acquire','culture_cross'):
                            if stage=='culture_acquire':rows=[q for q in p['practical_options'] if q.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                            else:rows=[q for q in p['practical_options'] if q.get('cross_object_attention_analytic_only') and q.get('world_request',{}).get('material_object_ref')==state['new']]
                            self.assertEqual(len(rows),1,(stage,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
                        if aid=='nadia' and stage in ('rest_exercise','culture_receive','culture_later'):
                            op='REST' if stage=='rest_exercise' else 'ORIENT'
                            q,=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id') is None]
                            if stage!='culture_receive':
                                fid='care-informed-rest' if stage=='rest_exercise' else 'care-and-culture'
                                rows=[x for x in q.get('historical_form_exercise_choices',[]) if x['source_form_ref']==fid]
                                if stage=='culture_later' and mode=='join_culture_decline':
                                    self.assertFalse(rows);return {'task':task,'action':'WAIT'}
                                self.assertEqual(len(rows),1,(stage,rows));return {'task':task,'practical_option_id':q['option_id'],'historical_form_exercise_ref':rows[0]['id']}
                            return {'task':task,'practical_option_id':q['option_id']}
                        if aid=='nadia' and stage=='later':
                            rows=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']=='supported_own_play' and o['operation']=='ORIENT']
                            self.assertEqual(bool(rows),mode in ('join','join_culture_decline'))
                            if rows:
                                o,q=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                            return {'task':task,'action':'WAIT'}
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
                    if stage=='independent':
                        e=p['experience'];sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')=='nadia')
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'own-play','kind':'PRACTICE','content':'Movement has its own felt significance.','cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
                    if stage=='receiving':
                        from modern_generation_port_r28 import exercised_power_candidate,exercised_power_meaning_check
                        q=next(q for q in p['historically_exercised_coregulation_sources'] if q.get('contrasted_particular_call_sources'))
                        state['join']=deepcopy(q)
                        self.assertEqual(len(q['contrasted_particular_call_sources']),2)
                        self.assertTrue(any(x.get('particular_unfinished_call') for x in p['historically_exercised_coregulation_sources']))
                        f=next(x for x in p['historically_exercised_formation_sources'] if x['source_form_ref']=='own-play' and x.get('actual_use_occurrence_ref'))
                        self.assertNotIn(f['prior_episode_ref'],[x['episode_ref'] for x in q['contrasted_particular_call_sources']])
                        state['form_offer']=deepcopy(f)
                        v={'form':{'id':'supported_own_play','kind':'TENSION','content':'Turning toward what is here may matter despite different lived calls.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['home']},'access':'tacit','tendencies':[{'action':'ORIENT','polarity':'APPROACH'},{'action':'ORIENT','polarity':'WITHHOLD'}]},'receiving_signs':[{'kind':'performed_orient','source_actor':'nadia'}],'additional_power_matches':[{'kind':'EXERCISED_COREGULATION_FORMATION','source_ref':q['id'],'prior_episode_ref':q['episode_ref']}]}
                        exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                        c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',f,v,p);self.assertIsNotNone(c)
                        self.assertEqual(c['formation_basis']['exercised_form_source_refs'],['own-play'])
                        self.assertEqual(set(c['formation_basis']['source_form_refs']),{'own-play',*[x['joined_particular_affect']['form_ref'] for x in q['contrasted_particular_call_sources']]})
                        if mode=='decline':return {'task':task,'candidates':[]}
                        if mode=='forge':c['formation_basis']['source_form_refs'].pop()
                        return {'task':task,'candidates':[c]}
                    if stage=='culture_acquire':return {'task':task,'candidates':p.get('historically_possible_cultural_references',[])}
                    if stage=='culture_receive':
                        from modern_generation_port_r28 import exercised_power_candidate,exercised_power_meaning_check
                        q,=[x for x in p.get('historically_exercised_cultural_inquiry_sources',[]) if x.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION']
                        f=next(x for x in p['historically_exercised_formation_sources'] if x['source_form_ref']=='care-informed-rest' and x.get('actual_use_occurrence_ref'))
                        self.assertTrue(any(x.get('source_kind')=='CONTRASTED_PARTICULAR_CALLS' for x in f['historical_ingredient']['acquisition_apprehension_ancestry']['sources']))
                        v={'form':{'id':'care-and-culture','kind':'PRACTICE','content':'The differences in calls and shared looking can both matter to my own attention.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_orient','source_actor':aid}],'additional_power_matches':[{'kind':'EXERCISED_CULTURAL_INQUIRY_FORMATION','source_ref':q['id'],'prior_episode_ref':q['episode_ref']}]}
                        exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v);c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',f,v,p);self.assertIsNotNone(c)
                        return {'task':task,'candidates':[c] if mode=='join' else []}
                    if stage=='further' and mode in ('join','join_culture_decline'):
                        from modern_generation_port_r28 import exercised_power_candidate
                        q=next(q for q in p['historically_exercised_formation_sources'] if q.get('source_form_ref')=='supported_own_play' and q.get('actual_use_occurrence_ref'))
                        a=q['historical_ingredient']['acquisition_apprehension_ancestry']['sources'];care=next(x for x in a if x['source_kind']=='CONTRASTED_PARTICULAR_CALLS')
                        self.assertEqual([x['call_kind'] for x in care['call_constituents']],['UNFINISHED_OWN_CALL','ACTUALLY_RECEIVED_RESPONSE'])
                        self.assertEqual([x['constituted_affect']['source_kind'] for x in care['call_constituents']],['PARTICULAR_CALL_NONRESPONSE_AFFECT','PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'])
                        self.assertEqual([x['constituted_affect']['personal_sense'] for x in care['call_constituents']],['This relation can matter differently in this experience.']*2)
                        self.assertTrue(care['not_actor_self_account_or_other_motive']);self.assertNotIn('aggregate_origin_care_digests',care)
                        v={'form':{'id':'care-informed-rest','kind':'PRACTICE','content':'A pause need not settle the earlier difference.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_rest','source_actor':'nadia'}],'additional_ingredient_matches':[]}
                        c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);return {'task':task,'candidates':[c]}
                    kind='RECEIVED_PARTICULAR_CARE'  if stage=='train' else ('PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT' if state['second'] else 'PARTICULAR_CALL_NONRESPONSE_AFFECT')
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage=='train' and state['count']:return {'task':task,'candidates':[]}
                    if stage not in ('train','call'):return {'task':task,'candidates':[]}
                    if stage=='call' and state['second']:rows=[q for q in rows if q['object_affect_ref']==state['first']]
                    q,=rows;state['count']+=1
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular significance','personal_sense':'This relation can matter differently in this experience.','course_orientation':'WITHHOLD' if stage=='train' else 'APPROACH'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY;w['holdings']={'mother':{'food':40. if mode in ('join','join_culture_decline') else 8.}}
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
                    state['stage']='independent';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    state['stage']='own_exercise';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    state['stage']='receiving'
                    if mode=='forge':
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaisesRegex(ValueError,'UNNAMED_CONTRASTED_PARTICULAR_CALL_SOURCE'):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                    else:
                        x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                        n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                        if mode=='decline':self.assertNotIn('supported_own_play',n['forms'])
                        else:
                            from um_sorok_organism.historical_formation import historical_form_standing
                            h=n['forms']['supported_own_play'];self.assertEqual(set(h['historical_formation']['source_form_refs']),{f['id'],g['id'],'own-play'})
                            self.assertEqual(h['historical_formation']['exercised_coregulation_use'],state['join'])
                            self.assertTrue(historical_form_standing(materialize(n,w),h))
                            cut=deepcopy(w);cut['material_provisioning_periods']=[]
                            self.assertFalse(historical_form_standing(materialize(n,cut),h))
                            cut=deepcopy(n);del cut['forms'][f['id']]
                            self.assertFalse(historical_form_standing(materialize(cut,w),h))
                            self.assertIn(h['id'],{q['id'] for q in compose(materialize(n,w),actor_access(n,w)).recruited})
                            r.close();r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                            n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                            b=h['historical_formation'];self.assertEqual(len(b['prior_episodes']),3)
                            self.assertEqual(b['exercised_form_source_refs'],['own-play'])
                            for key in ('exercised_coregulation_source_ref','exercised_coregulation_use'):
                                cut=deepcopy(n);cut['forms'][h['id']]['historical_formation'].pop(key)
                                self.assertFalse(historical_form_standing(materialize(cut,w),cut['forms'][h['id']]))
                            cut=deepcopy(n);cut['forms'][h['id']]['historical_formation']['source_form_refs'].append(root['id'])
                            self.assertFalse(historical_form_standing(materialize(cut,w),cut['forms'][h['id']]))
                            for part in state['join']['contrasted_particular_call_sources']:
                                cut=deepcopy(n);cut['lived_genesis_episodes']=[e for e in cut['lived_genesis_episodes'] if e['id']!=part['episode_ref']]
                                self.assertFalse(historical_form_standing(materialize(cut,w),h))
                                self.assertTrue(historical_form_standing(materialize(cut,w),cut['forms']['own-play']))
                            use=b['exact_composition_world_receipts']['sources']['own-play'];cut=deepcopy(w)
                            cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=use['own_sign_ref']]
                            self.assertFalse(historical_form_standing(materialize(n,cut),h))
                        if mode=='decline':
                            r.close();r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                        state['stage']='later';later=r.step('nadia');self.assertEqual(later['attempt'],'ORIENT' if mode in ('join','join_culture_decline') else 'WAIT')
                        state['stage']='further';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                        n=r.ledger.actor('nadia')[1];self.assertEqual('care-informed-rest' in n['forms'],mode in ('join','join_culture_decline'));self.assertFalse(n['projects']);self.assertFalse(n['self_model'])
                        if mode in ('join','join_culture_decline'):
                            cut=deepcopy(r.ledger.world()[1]);cut['material_provisioning_periods']=[]
                            self.assertFalse(historical_form_standing(materialize(n,cut),n['forms']['care-informed-rest']))
                            # Continue the very same newborn history, no replacement body or psyche.
                            state['stage']='rest_exercise';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                            n=r.ledger.actor('nadia')[1];prior_age=n['age_days'];prior_motor=n['body']['motor'];prior_world=r.ledger.world()[1]
                            state['stage']='period';pp=r.background(12,[],electing_actor_ids=['mother'])
                            grown=r.ledger.actor('nadia')[1];self.assertEqual(grown['age_days'],prior_age+12);self.assertGreaterEqual(grown['body']['motor'],prior_motor)
                            self.assertEqual(grown['experienced_care_events'],n['experienced_care_events']);self.assertEqual(r.ledger.world()[1]['public_history'],prior_world['public_history']);self.assertEqual(r.ledger.world()[1]['material_provisioning_periods'][-1]['consumed_food_units'],12.)
                            state['stage']='quiet';self.assertEqual(r.step('mother',requested_action='MAKE_OBJECT')['status'],'PERFORMED');state['old']=next(iter(r.ledger.world()[1]['material_objects']))
                            self.assertEqual(r.step('mother',requested_action='SPEAK',object_ref=state['old'])['status'],'PERFORMED')
                            state['stage']='culture_acquire';self.assertEqual(r.step('nadia')['attempt'],'INSPECT');self.assertEqual(len(r.ledger.actor('nadia')[1]['cultural_reference_practices']),1)
                            state['stage']='quiet';self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED');self.assertEqual(r.step('mother',requested_action='MAKE_OBJECT')['status'],'PERFORMED');state['new']=next(x for x in r.ledger.world()[1]['material_objects'] if x!=state['old'])
                            state['stage']='culture_cross';self.assertEqual(r.step('nadia')['attempt'],'INSPECT')
                            state['stage']='culture_receive';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                            n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];self.assertEqual('care-and-culture' in n['forms'],mode=='join');self.assertFalse(n['projects']);self.assertFalse(n['self_model']);self.assertEqual(n['body']['language'],0.)
                            if mode=='join':
                                h=n['forms']['care-and-culture'];self.assertTrue(historical_form_standing(materialize(n,w),h))
                                for sign in [v['sign_ref'] for v in h['historical_formation']['exact_composition_world_receipts']['cultural_inquiry_occurrences']['occurrences'].values()]:
                                    cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=sign];self.assertFalse(historical_form_standing(materialize(n,cut),h))
                                cut=deepcopy(w);cut['material_provisioning_periods']=[];self.assertFalse(historical_form_standing(materialize(n,cut),h))
                            else:self.assertTrue(historical_form_standing(materialize(n,w),n['forms']['care-informed-rest']))
                            r.close();r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                            state['stage']='culture_later';self.assertEqual(r.step('nadia')['attempt'],'ORIENT' if mode=='join' else 'WAIT')

                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
