"""RŪḤ: an immature organism's own activity becomes a further source.

No adult backfill, motif, lexical concept, measured milestone, or assumed
healthy developmental trajectory. Actual feeding and rest are ordinary
material preconditions in this sourcefree court, not a psychological law.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

from um_sorok_organism.types import newborn,adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment


class ChildFurtherAcquisition(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'practice','count':0,'offers':[],'descendants':[]}
        fid='recurrent-bodily-organization'
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary interval.'}
            if p.get('actor',{}).get('id')!='nadia':
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            stage=state['stage']
            if task=='actor_attempt':
                if stage in ('exercise','exercise_aggregate'):
                    source=fid if stage=='exercise' else 'ordinary-practice-reorganization'
                    rows=[(o,q) for o in p['practical_options'] if o['operation']=='PRACTICE'
                          for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']==source]
                    self.assertEqual(len(rows),1)
                    o,q=rows[0]
                    return {'task':task,'practical_option_id':o['option_id'],
                            'historical_form_exercise_ref':q['id']}
                return {'task':task,'action':'PRACTICE' if stage in ('practice','aggregate_repractice') else 'SING' if stage in ('aggregate_receive','aggregate_recursive_receive') else 'SIGNAL' if stage=='signal' else 'REST'}
            if task!='development':raise AssertionError(task)
            e=p['experience']
            if e.get('status')!='PERFORMED':return {'task':task,'candidates':[]}
            if stage in ('aggregate_receive','aggregate_repractice','aggregate_recursive_receive'):
                receiving='PRACTICE' if stage=='aggregate_repractice' else 'SING'
                source='ordinary-practice-reorganization' if stage=='aggregate_recursive_receive' else fid
                self.assertEqual(e.get('own_action'),receiving)
                rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[])
                      if q.get('anchor_formed_source_ref')==source and q.get('receiving_operation')==receiving]
                state['aggregate_offers']=deepcopy(rows)
                if mode=='aggregate_unsupported':self.assertFalse(rows);return {'task':task,'candidates':[]}
                q,=rows
                if mode=='aggregate_decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'ordinary-practice-reorganization' if receiving=='PRACTICE' else 'ordinary-vocal-opening',
                    'kind':'PRACTICE',
                    'content':'A continued bodily practice can have a different personal significance.' if receiving=='PRACTICE' else 'The familiar bodily opening has a new vocal possibility.',
                    'access':'tacit','cues':['performed_'+receiving.lower()],'enables':[receiving],
                    'scope':{'locations':['home']}},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                        'prior_episode_refs':[q['prior_episode_ref']],
                        'source_form_refs':[source],'exercised_form_source_refs':[source],
                        'aggregate_practice_basis_ref':q['id'],
                        'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}}]}
            if stage=='receive' and e.get('own_action')=='REST':
                rows=[q for q in p.get('historically_exercised_formation_sources',[])
                      if q['source_form_ref']==fid and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
                state['descendants'].extend(deepcopy(rows));q,=rows
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c.get('source_actor')=='nadia')
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'rest-after-bodily-exercise','kind':'TENSION','content':'A bodily possibility can be suspended and resumed.',
                    'access':'tacit','cues':['performed_rest'],'enables':['REST'],
                    'scope':{'locations':['home']},'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                       'source_form_refs':[fid],'exercised_form_source_refs':[fid],
                       'prior_episode_refs':[q['prior_episode_ref']]}}]}
            if stage!='practice' or e.get('own_action')!='PRACTICE':return {'task':task,'candidates':[]}
            state['count']+=1;count=state['count']
            sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_practice' and c.get('source_actor')=='nadia')
            other=next(c for c in e['perceived_cues'] if c['kind']=='coactor_present' and c.get('source_actor')=='mother')
            def ingredient(n):
                return {'kind':'ADD_FORM','form':{'id':'lived-movement-'+str(n),'kind':'TENSION',
                    'content':'Continued movement' if n==1 else 'Hesitation within movement',
                    'access':'tacit','cues':['coactor_present'],'enables':['PRACTICE'],
                    'scope':{'locations':['home'],'counterpart':'mother'},
                    'tendencies':([{'action':'PRACTICE','polarity':'APPROACH' if n==1 else 'WITHHOLD'}]
                                  if mode!='no_second_current' or n==1 else [])},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id'],other['id']],
                         'prior_episode_refs':[],'source_form_refs':[]}}
            if count==1:
                return {'task':task,'candidates':[ingredient(1),ingredient(2)] if mode=='same_origin' else [ingredient(1)]}
            if count==2 and mode!='same_origin':return {'task':task,'candidates':[ingredient(2)]}
            offers=[q for q in p.get('historically_possible_recurrent_formations',[])
                    if q.get('configuration_kind')=='EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE']
            if count==14:
                state['offers']=deepcopy(offers)
                if mode in ('decline','no_second_current','same_origin'):return {'task':task,'candidates':[]}
                if mode=='company_variation':
                    variant=[q for q in offers if q.get('company_variation')]
                    q,=variant
                    self.assertEqual({tuple(x) for x in q['company_variation']['company_fields']},
                                     {('mother',),('father','mother')})
                else:
                    q,=offers
                self.assertEqual(q['receiving_operation'],'PRACTICE')
                self.assertGreaterEqual(len(q['prior_episode_refs']),3)
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':fid,'kind':'TENSION','content':'Repeated movement may continue despite hesitation.',
                    'access':'tacit','cues':['performed_practice'],'enables':['PRACTICE'],
                    'scope':{'locations':['home']},'tendencies':[{'action':'PRACTICE','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                         'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[],
                         'recurrent_configuration_basis_ref':'invented' if mode=='forge' else q['id']}}]}
            return {'task':task,'candidates':[]}

        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world();w['sites']['home']['food']=40
            w['holdings']={'mother':{'food':30}}
            n=newborn('nadia','Nadia');m=adult('mother','Mother')
            people=[n,m]
            if mode=='company_variation':people.append(adult('father','Father',location='workshop'))
            r.ledger.initialize(w,people)
            if mode.startswith('aggregate_'):
                # The existing native exploratory-vocal owner requires
                # actual earlier signal plus supported ordinary signaling.
                # No forced SING and no artificial form granting its means.
                state['stage']='signal'
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                a=r.ledger.actor('nadia')[1]
                anchor=next(e for e in a['power_exercises'] if e['operation']=='SIGNAL'
                            and e.get('actor_selected_preproject_exercise'))
                start=r.ledger.world()[1]['clock']
                sr=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE',
                    'actor':'nadia','location':'home','start_clock':start,'end_clock':start+100,
                    'max_hours_per_active_day':1,'description':'bounded ordinary signal participation',
                    'operation':'SIGNAL','preproject_exercise_ref':anchor['id']})['source_ref']
                period=r.background(100,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia',
                    'location':'home','source_ref':sr,'hours_per_active_day':1,
                    'provisional_exposure_fraction':1.,'operation':'SIGNAL',
                    'mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':anchor['id']}])['period']
                self.assertTrue(period['qualified_aggregate_practice_refs'])
            for j in range(14):
                if mode=='company_variation' and j in (5,10):
                    self.assertEqual(r.step('father',requested_action='MOVE',
                        object_ref='home' if j==5 else 'workshop')['status'],'PERFORMED')
                if j%3==0:
                    state['stage']='feed'
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    state['stage']='rest'
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                state['stage']='practice'
                if j==13 and mode=='forge':
                    before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    with self.assertRaises(InvalidDevelopment):r.step('nadia')
                    self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']))
                    return
                result=r.step('nadia')
                self.assertEqual((result['attempt'],result['status']),('PRACTICE','PERFORMED'))
                n=r.ledger.actor('nadia')[1]
                # Fixture scope, not a human developmental health threshold.
                self.assertGreater(n['body']['nutrition'],.35)
            offered=mode not in ('no_second_current','same_origin')
            self.assertEqual(bool(state['offers']),offered)
            n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
            formed=mode in ('admit','company_variation') or mode.startswith('aggregate_')
            self.assertEqual(fid in n['forms'],formed)
            self.assertEqual(n['role'],'child')
            self.assertEqual(n['body']['language'],0.)
            self.assertFalse(n['projects'])
            self.assertFalse(n['relational_motifs'])
            self.assertTrue(world['material_feeding_events'])
            if formed:
                f=n['forms'][fid];b=f['historical_formation']['recurrent_configuration_basis']
                self.assertTrue(historical_form_standing(n,f))
                self.assertTrue(f['historical_formation']['retained_prior_episode_dependency'])
                if mode=='company_variation':
                    self.assertIn('company_variation',b)
                    cut=deepcopy(n)
                    variant_event=next(e['event_ref'] for e in cut['lived_genesis_episodes']
                        if e['event_ref'] in b['prior_event_refs'] and
                        any(q.get('source_actor')=='father' for q in e.get('personally_perceived_sign_sources',[])))
                    next(p for p in cut['evidence_paths'] if p['event']==variant_event).pop('situated_coactivation_analytic_only')
                    self.assertFalse(historical_form_standing(cut,f))
                # The actual recurrent currents and their sources, not just
                # repetition, are necessary. Existing first powers survive.
                cut=deepcopy(n);event=b['prior_event_refs'][0]
                path=next(p for p in cut['evidence_paths'] if p['event']==event)
                path.pop('situated_coactivation_analytic_only')
                self.assertFalse(historical_form_standing(cut,f))
                self.assertTrue(historical_form_standing(cut,cut['forms']['lived-movement-1']))
                cut=deepcopy(n);cut['forms']['lived-movement-2']['tendencies'][0]['polarity']='APPROACH'
                self.assertFalse(historical_form_standing(cut,f))
                self.assertIn(fid,{q['id'] for q in compose(materialize(n,world),actor_access(n,world)).recruited})
                r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
                state['stage']='exercise'
                q=r.step('nadia');self.assertEqual((q['attempt'],q['status']),('PRACTICE','PERFORMED'))
                if mode.startswith('aggregate_'):
                    n=r.ledger.actor('nadia')[1]
                    anchor=next(x for x in reversed(n['power_exercises'])
                                if x['operation']=='PRACTICE' and x.get('actor_selected_preproject_exercise'))
                    start=r.ledger.world()[1]['clock'];days=180
                    source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE',
                        'actor':'nadia','location':'home','start_clock':start,'end_clock':start+days,
                        'max_hours_per_active_day':1,'description':'bounded ordinary bodily practice',
                        'operation':'PRACTICE','preproject_exercise_ref':anchor['id']})['source_ref']
                    proc={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home',
                        'source_ref':source,'hours_per_active_day':1,'provisional_exposure_fraction':1.,
                        'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':anchor['id']}
                    prior_episodes=deepcopy(n['lived_genesis_episodes'])
                    period=r.background(days,[proc] if mode!='aggregate_unsupported' else [])['period']
                    self.assertEqual(r.ledger.actor('nadia')[1]['lived_genesis_episodes'],prior_episodes)
                    # The period is not itself an act of feeding or rest.
                    # Restore actual modeled material conditions by actual
                    # native acts before requesting a new independent choice.
                    state['stage']='feed'
                    for _ in range(2):
                        self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                        self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    state['stage']='rest';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    state['stage']='aggregate_repractice' if mode=='aggregate_recursive' else 'aggregate_receive'
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
                    if mode=='aggregate_recursive':
                        first=n['forms']['ordinary-practice-reorganization']
                        first_basis=first['historical_formation']['aggregate_practice_basis']
                        self.assertEqual(first_basis['source_operation'],first_basis['receiving_operation'])
                        self.assertIn(first_basis['practice_ref'],period['qualified_aggregate_practice_refs'])
                        self.assertTrue(historical_form_standing(materialize(n,world),first))
                        # A second elected actual exercise and independent
                        # interval, not reuse of the first period's dose.
                        state['stage']='exercise_aggregate'
                        self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                        n=r.ledger.actor('nadia')[1]
                        anchor=next(x for x in reversed(n['power_exercises']) if x['operation']=='PRACTICE'
                                    and x.get('actor_selected_preproject_exercise'))
                        start=r.ledger.world()[1]['clock'];days=30
                        source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE',
                            'actor':'nadia','location':'home','start_clock':start,'end_clock':start+days,
                            'max_hours_per_active_day':1,'description':'later bounded bodily practice',
                            'operation':'PRACTICE','preproject_exercise_ref':anchor['id']})['source_ref']
                        proc={**proc,'source_ref':source,'preproject_exercise_ref':anchor['id']}
                        earlier=deepcopy(n['lived_genesis_episodes'])
                        second=r.background(days,[proc])['period']
                        self.assertEqual(r.ledger.actor('nadia')[1]['lived_genesis_episodes'],earlier)
                        state['stage']='feed';r.step('mother',requested_action='REST')
                        self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                        state['stage']='rest';r.step('nadia')
                        state['stage']='aggregate_recursive_receive'
                        self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                        n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
                        g=n['forms']['ordinary-vocal-opening'];last=g['historical_formation']['aggregate_practice_basis']
                        self.assertEqual(last['anchor_formed_source_ref'],first['id'])
                        self.assertIn(last['practice_ref'],second['qualified_aggregate_practice_refs'])
                        self.assertNotEqual(last['practice_ref'],first_basis['practice_ref'])
                        self.assertTrue(historical_form_standing(materialize(n,world),g))
                        # Losing either earlier or later material support
                        # must remove the dependent meaning, not its root.
                        for doomed in (period['id'],second['id']):
                            cut=deepcopy(world)
                            cut['historical_periods']=[q for q in cut['historical_periods'] if q['id']!=doomed]
                            self.assertFalse(historical_form_standing(materialize(n,cut),g))
                            self.assertTrue(historical_form_standing(materialize(n,cut),f))
                            self.assertEqual(historical_form_standing(materialize(n,cut),first),doomed==second['id'])
                        self.assertTrue(r.verify()['valid']);return
                    accepted=mode=='aggregate_admit'
                    self.assertEqual('ordinary-vocal-opening' in n['forms'],accepted)
                    if accepted:
                        g=n['forms']['ordinary-vocal-opening'];b2=g['historical_formation']['aggregate_practice_basis']
                        self.assertEqual(b2['anchor_formed_source_ref'],fid)
                        self.assertIn(b2['practice_ref'],period['qualified_aggregate_practice_refs'])
                        self.assertTrue(historical_form_standing(materialize(n,world),g))
                        self.assertIn(b2['id'],materialize(n,world).qualified_aggregate_formed_anchor_refs)
                        cut=deepcopy(world)
                        anchor_sign=b2['anchor_formed_exercise']['received_sign_refs'][0]
                        cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=anchor_sign]
                        self.assertNotIn(b2['id'],materialize(n,cut).qualified_aggregate_formed_anchor_refs)
                        self.assertFalse(historical_form_standing(materialize(n,cut),g))
                        self.assertTrue(historical_form_standing(materialize(n,cut),f))
                        cut=deepcopy(world);cut['historical_periods']=[]
                        self.assertFalse(historical_form_standing(materialize(n,cut),g))
                        self.assertTrue(historical_form_standing(materialize(n,cut),f))
                        cut=deepcopy(n);path=next(p for p in cut['evidence_paths'] if p['event']==b2['anchor_formed_exercise']['event_ref'])
                        path.pop('pre_world_operative_policy_witness_analytic_only')
                        self.assertFalse(historical_form_standing(cut,g))
                        self.assertTrue(historical_form_standing(cut,f))
                    self.assertTrue(r.verify()['valid']);return
                state['stage']='receive'
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
                g=n['forms']['rest-after-bodily-exercise']
                self.assertTrue(historical_form_standing(n,g))
                self.assertEqual(g['historical_formation']['qualified_operations'],['REST'])
                self.assertIn(g['id'],{q['id'] for q in compose(materialize(n,world),actor_access(n,world)).recruited})
                self.assertEqual(len(state['descendants']),1)
                self.assertFalse(n['projects'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_formed_power_across_supported_ordinary_life(self):
        for mode in ('aggregate_admit','aggregate_decline','aggregate_unsupported','aggregate_recursive'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.arm(Path(d)/'life.db',mode)

    def test_direct_recurrence_and_further_child_acquisition(self):
        for mode in ('admit','decline','no_second_current','same_origin','forge','company_variation'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.arm(Path(d)/'life.db',mode)


if __name__=='__main__':unittest.main()
