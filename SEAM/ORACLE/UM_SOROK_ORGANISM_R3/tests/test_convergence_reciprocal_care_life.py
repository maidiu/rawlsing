"""Actual child call, own caregiver valuation and later independently elected care.
Controlled semantic alternatives, no inferred shared mind or duty.
"""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.types import digest
from tests.test_h39_m2_dependent_mobility import mobility_world

class ReciprocalCareLife(unittest.TestCase):
    def arm(self,db,mode,extended=False):
        phase={'name':'origin','care_offers':[],'child_offers':[]}
        def affect(b,orientation='APPROACH'):
            return {'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'particular significance',
                    'personal_sense':'This actual relation may matter differently now.', 'course_orientation':orientation}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p.get('actor',{}).get('id');stage=phase['name']
            if task=='actor_attempt':
                if aid=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'CARE'}
                if aid=='nadia' and stage=='call':
                    q,=[q for q in p['practical_options'] if q['grounds_status']=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                    return {'task':task,'practical_option_id':q['option_id']}
                if aid=='mother' and stage=='later_care':
                    rows=[q for q in p['practical_options'] if q['grounds_status']=='PARTICULAR_CARE_RESPONSE_AFFECT_COURSE']
                    phase['care_offers'].append(deepcopy(rows))
                    if rows and mode!='decline_exercise':
                        q,=rows;return {'task':task,'practical_option_id':q['option_id']}
                if extended and aid=='nadia' and stage=='exercise':
                    rows=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']=='reciprocal-exploration' and o['operation']=='PRACTICE']
                    if rows:
                        o,q=rows[0];return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                    return {'task':task,'action':'WAIT'}
                if extended and aid=='nadia' and stage=='orient':return {'task':task,'action':'ORIENT'}
                if extended and stage=='produce' and aid=='father':
                    q,=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')=='work']
                    return {'task':task,'practical_option_id':q['option_id']}
                if extended and stage=='purchase' and aid=='mother':
                    q,=[q for q in p['practical_options'] if q['operation']=='BUY_FOOD' and q.get('project_id')=='shopping']
                    return {'task':task,'practical_option_id':q['option_id']}
                if extended and stage=='feed' and aid=='mother':
                    rows=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia']
                    # Existing selected feeding source is independent of the motive.
                    rows=[q for q in rows if q.get('selected_feeding_source')=='GIVER_HELD_FOOD'] or rows
                    self.assertTrue(rows)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='nadia' and stage=='explore':
                    q,=[q for q in p['practical_options'] if q['operation']=='PRACTICE' and q.get('project_id') is None]
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            rows=p.get('historically_possible_lived_affects',[])
            if aid=='mother' and stage=='call':
                q,=[q for q in rows if q['source_kind']=='OWN_PARTICULAR_CARE_RESPONSE']
                self.assertEqual(q['own_care_response_scope'],{'recipient_ref':'nadia','location':'workshop'})
                self.assertNotIn('received_care_affect_source',q)
                if mode=='decline_mother':return {'task':task,'candidates':[]}
                q=deepcopy(q)
                if mode=='forge':q['own_care_response_source']['recipient_ref']='father'
                return {'task':task,'candidates':[affect(q,'WITHHOLD' if mode=='withhold' else 'APPROACH')]}
            if aid!='nadia':return {'task':task,'candidates':[]}
            if stage=='acquire':
                from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
                return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
            kinds={'origin':'RECEIVED_PARTICULAR_CARE','later':'RECONSTITUTED_PARTICULAR_CARE',
                   'call':'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT','later_care':'RECEIVED_PARTICULAR_CARE'}
            if stage in kinds:
                rows=[q for q in rows if q['source_kind']==kinds[stage]]
                if rows and not(stage=='call' and mode=='decline_child'):
                    q,=rows;return {'task':task,'candidates':[affect(q,'WITHHOLD' if stage=='later' else 'APPROACH')]}
            if extended and stage=='orient':
                rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='reciprocal-exploration' and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
                phase['attention_offers']=deepcopy(rows)
                if rows:
                    q=rows[0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')=='nadia')
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'form':{'id':'reciprocal-attention','kind':'PRACTICE','content':'Turning toward what is here.','access':'tacit','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':[e['location']]}},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']], 'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['reciprocal-exploration'],'exercised_form_source_refs':['reciprocal-exploration']}}]}
            if stage=='explore':
                rows=p.get('historically_possible_care_explorations',[]);phase['child_offers'].append(deepcopy(rows))
                if rows and mode!='decline_explore':
                    q,=rows;e=p['experience'];return {'task':task,'candidates':[{'kind':'ADD_FORM','care_exploration_basis_ref':q['id'],
                        'form':{'id':'reciprocal-exploration','kind':'TENSION','content':'Moving in this particular presence.',
                            'access':'tacit','cues':['practice'],'enables':['PRACTICE'],'scope':{'locations':[q['location']],'counterpart':q['giver_ref']},
                            'tendencies':[{'action':'PRACTICE','polarity':'APPROACH','cue_terms':[]}]},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref'],q['presence_ref']],
                            'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[q['affect_form_ref']],
                            'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.20
            r.ledger.initialize(w,people)
            def step(a,op,**kw):
                q=r.step(a,requested_action=op,**kw);self.assertEqual((q['attempt'],q['status']),(op,'PERFORMED'));return q
            step('mother','CARE',target='nadia');phase['name']='travel';step('mother','CARRY_CHILD',target='nadia',object_ref='workshop')
            phase['name']='later';step('mother','CARE',target='nadia');phase['name']='acquire';step('nadia','ORIENT')
            phase['name']='call';before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
            if mode=='forge':
                with self.assertRaisesRegex(ValueError,'LIVED_AFFECT_UNISSUED_HISTORY'):r.step('nadia')
                self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.ledger.events()));return
            call=r.step('nadia');self.assertEqual((call['attempt'],call['status']),('SIGNAL','PERFORMED'))
            a=r.ledger.actor('mother')[1];w=r.ledger.world()[1];roots=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='OWN_PARTICULAR_CARE_RESPONSE']
            self.assertEqual(len(roots),int(mode!='decline_mother'));initial_world=digest(w)
            if roots:
                f=roots[0];self.assertTrue(lived_affect_standing(materialize(a,w),f));self.assertEqual(f['scope'],{'locations':['workshop'],'counterpart':'nadia'})
                for key in ('care_contribution_episodes','participation_history','lived_genesis_episodes','evidence_paths'):
                    cut=deepcopy(a);cut[key]=[];self.assertFalse(lived_affect_standing(materialize(cut,w),f),key)
                # Objective world cuts do not delete the actor's local history.
                from um_sorok_organism.historical_received_care_affect import qualified_own_care_response_refs
                b=f['lived_affect']['basis'];src=b['own_care_response_source']
                self.assertIn(f['id'],qualified_own_care_response_refs(w,a))
                for cut in ('event','response','call_sign','care_sign','wrong_target','duplicate'):
                    bad=deepcopy(w);event=next(q for q in bad['public_history'] if q.get('primary_occurrence_cue_ref')==src['call_sign_ref'])
                    if cut=='event':bad['public_history'].remove(event)
                    elif cut=='response':event['coactor_contribution_cue_refs']=[]
                    elif cut=='call_sign':bad['cues']=[q for q in bad['cues'] if q['id']!=src['call_sign_ref']]
                    elif cut=='care_sign':bad['cues']=[q for q in bad['cues'] if q['id']!=src['own_care_sign_ref']]
                    elif cut=='wrong_target':event['target']='father'
                    else:bad['public_history'].append(deepcopy(event))
                    self.assertTrue(lived_affect_standing(a,f),cut)
                    self.assertFalse(lived_affect_standing(materialize(a,bad),f),cut)
                    self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,bad),actor_access(a,bad)).recruited},cut)
                    self.assertTrue(lived_affect_standing(materialize(a,w),f),cut)
                from dataclasses import replace
                access=actor_access(a,w);absent=replace(access,cues=[q for q in access.cues if q.get('source_actor')!='nadia'])
                self.assertNotIn(f['id'],[q['id'] for q in compose(materialize(a,w),absent).recruited])
                self.assertFalse(any(q.get('grounds_status')=='PARTICULAR_CARE_RESPONSE_AFFECT_COURSE' for o in compose(materialize(a,w),absent).candidate_actions for q in o.get('practical_alternatives',[])))
            phase['name']='gap'
            for _ in range(3):step('mother','REST')
            for _ in range(3):step('nadia','WAIT')
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
            phase['name']='later_care';pre=r.ledger.actor('nadia')[1]['body']['comfort'];q=r.step('mother')
            elected=mode not in ('decline_mother','decline_exercise')
            self.assertEqual((q['attempt'],q['status']),('CARE' if elected else 'WAIT','PERFORMED'))
            self.assertEqual(bool(phase['care_offers'][-1]),mode!='decline_mother')
            if elected:
                option,=phase['care_offers'][-1];self.assertEqual(option['world_request']['addressed_party_ref'],'nadia')
                a=r.ledger.actor('mother')[1];path=a['evidence_paths'][-1]
                self.assertEqual(path['selected_particular_care_response_currents_analytic_only'],option['particular_care_response_currents_analytic_only'])
                self.assertGreater(r.ledger.actor('nadia')[1]['body']['comfort'],pre)
            phase['name']='explore';q=r.step('nadia');self.assertEqual((q['attempt'],q['status']),('PRACTICE','PERFORMED'))
            a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
            formed=elected and mode!='decline_explore'
            self.assertEqual(bool(phase['child_offers'][-1]),elected)
            self.assertEqual('reciprocal-exploration' in a['forms'],formed)
            if formed:self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['reciprocal-exploration']))
            self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
            if extended:
                phase['name']='exercise';x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('PRACTICE' if formed else 'WAIT','PERFORMED'))
                phase['name']='orient';x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('ORIENT','PERFORMED'))
                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                self.assertEqual('reciprocal-attention' in a['forms'],formed)
                if formed:self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['reciprocal-attention']))
                # Independent labor and procurement, not a fictional reward for care.
                phase['name']='produce';old=r.ledger.world()[1];x=r.step('father');self.assertEqual((x['attempt'],x['status']),('WORK','PERFORMED'))
                new=r.ledger.world()[1];self.assertEqual(new['accounts']['father']-old['accounts']['father'],.25)
                self.assertEqual(new['sites']['workshop']['food']-old['sites']['workshop']['food'],2.)
                phase['name']='purchase';x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('BUY_FOOD','PERFORMED'))
                phase['name']='feed';nutrition=r.ledger.actor('nadia')[1]['body']['nutrition'];x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('FEED','PERFORMED'))
                self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],nutrition)
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1]
                self.assertEqual(sum(w['accounts'].values()),sum(old['accounts'].values()))
                self.assertEqual('reciprocal-attention' in a['forms'],formed)
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events());r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
                self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.ledger.events()));self.assertTrue(r.verify()['valid'])
            return initial_world
        finally:r.close()

    def test_actual_reciprocal_affective_life_and_later_exploration(self):
        worlds=[]
        for mode in ('accept','withhold','decline_mother','decline_child','decline_exercise','decline_explore','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                h=self.arm(Path(d)/'life',mode)
                if h is not None:worlds.append(h)
        self.assertEqual(len(set(worlds)),1)

    def test_continuing_attention_and_independent_household_reproduction(self):
        for mode in ('accept','decline_explore','decline_mother'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode,extended=True)
