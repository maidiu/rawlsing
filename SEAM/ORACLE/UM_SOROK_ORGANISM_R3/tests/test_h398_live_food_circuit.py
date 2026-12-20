"""H398–401: close actual finite food gaps without inventing a seller or family."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (STOCK_POLICY,FOOD_PRODUCTION_POLICY,PROSPECTIVE_FOOD_PRODUCTION_POLICY,
    SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY,PROSPECTIVE_STOCK_CIRCULATION_POLICY,actual_shared_food_allotment,
    institutional_supply_contracts,food_production_contract,current_feeding_sources)
from tests.test_h285_controllerless_stock import elected_service
from tests.test_h37_m2_food_production_household import household,semantic

def allotment(source,destination,owner,due,units):
    return {'id':'food-allot','source_ref':'independent finite material distribution premise',
        'policy':SUPPLY_SHARED_FOOD_ALLOTMENT_POLICY,'supplier_site':source,'supplier':owner,
        'buyer_site':destination,'buyer':None,'commodity':'food','first_due':due,'last_due':due,'interval':1,
        'units_per_delivery':units,'unit_price':0.}

class LiveFoodCircuit(unittest.TestCase):
    def test_existing_controllerless_food_to_existing_shared_site(self):
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                w=blank_world();w['sites']['home']['food']=0.
                w['sites']['market']={'stock':12.,'food':12.,'access':'public','stock_production_input':2.,
                    'controllerless_stock_production':{'policy':STOCK_POLICY,'source_ref':'existing independent stock premise',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.}}
                db=str(Path(d)/'life');svc=elected_service();r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('m','M','home'),adult('t','T','home')])
                    self.assertEqual(r.step('m',requested_action='EAT')['status'],'BLOCKED')
                    w=r.ledger.world()[1];actors=r.ledger.actors();cash=deepcopy(w['accounts'])
                    spec={'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,'source_ref':'local independent food allocation',
                        'at_world_clock':1,'contracts':[allotment('market','home',None,2,6.)]}
                    for key,value in (('buyer','m'),('supplier','fake-seller'),('unit_price',1.),('commodity','stock'),('buyer_site','workshop')):
                        bad=deepcopy(spec);bad['contracts'][0][key]=value
                        with self.assertRaises(ValueError):r.post_sourcefree_stock_circulation(bad)
                        self.assertEqual((r.ledger.world()[1],r.ledger.actors()),(w,actors))
                    self.assertEqual(r.post_sourcefree_stock_circulation(spec)['status'],'POSTED_SOURCEFREE')
                    after=r.ledger.world()[1];self.assertEqual(after['sites'],w['sites']);self.assertEqual(r.ledger.actors(),actors)
                    self.assertEqual(r.step('t',requested_action='WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];row=actual_shared_food_allotment(w,'food-allot',2)
                    self.assertEqual(row['food_units_delivered'],6.)
                    self.assertEqual(w['sites']['market']['food'],6.);self.assertEqual(w['sites']['home']['food'],6.)
                    self.assertEqual(w['sites']['market']['stock'],12.);self.assertEqual(w['sites']['market']['stock_production_input'],2.)
                    from um_sorok_organism.practical_inquiry import POSTED_STOCK_RESULT_POLICY
                    snapshot=(r.ledger.world(),r.ledger.actors())
                    with self.assertRaisesRegex(ValueError,'POSTED_STOCK_RESULT_NO_ACTUAL_LOCAL_SETTLEMENT'):
                        r.post_sourcefree_stock_result_notice({'policy':POSTED_STOCK_RESULT_POLICY,'source_ref':'food is not stock feedstock',
                            'at_world_clock':2,'contract_ref':'food-allot','delivery_clock':2,'location':'home','effective_until':None})
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snapshot)
                    self.assertEqual(w['accounts'],cash);self.assertEqual(w['relations'],after['relations'])
                    for aid in ('m','t'):
                        self.assertIn('SHARED_SITE_FOOD',current_feeding_sources(w,aid,'home',self_meal=True))
                        result=r.step(aid,requested_action='EAT' if elect else 'WAIT')
                        self.assertEqual(result['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],4. if elect else 6.)
                    self.assertEqual(actual_shared_food_allotment(w,'food-allot',2),row)
                    self.assertEqual(w['accounts'],cash)
                    bad=deepcopy(w);bad['institutional_supply_history'][0]['delivered_units']=7.
                    with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_prospective_existing_controlled_conversion_and_later_food_allotment(self):
        with TemporaryDirectory() as d:
            w,people=household(inputs=2,initial_food=0);contract=w['sites']['workshop'].pop('food_production')
            db=str(Path(d)/'life');svc=semantic({});r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,people)
                self.assertEqual(r.step('father')['status'],'PERFORMED')
                w=r.ledger.world()[1];actors=r.ledger.actors();old=deepcopy(w['material_claims'])
                self.assertEqual(w['sites']['workshop']['stock'],4.)
                self.assertFalse(any('food_production' in q for q in old))
                contract['effective_from']=1
                spec={'policy':PROSPECTIVE_FOOD_PRODUCTION_POLICY,'source_ref':contract['source_ref'],
                      'location':'workshop','at_world_clock':1,'contract':contract}
                for mode in ('past','controller','rate'):
                    bad=deepcopy(spec)
                    if mode=='past':bad['contract']['effective_from']=0
                    elif mode=='controller':bad['contract']['controller']='father'
                    else:bad['contract']['units_per_work_beat']=0.
                    with self.assertRaises(ValueError):r.post_sourcefree_food_production(bad)
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),(w,actors))
                self.assertEqual(r.post_sourcefree_food_production(spec)['status'],'POSTED_SOURCEFREE')
                posted=r.ledger.world()[1]
                self.assertEqual({k:v for k,v in posted['sites']['workshop'].items() if k!='food_production'},w['sites']['workshop'])
                self.assertEqual(posted['accounts'],w['accounts']);self.assertEqual(posted['material_claims'],old)
                self.assertEqual(r.ledger.actors(),actors)
                self.assertEqual(r.post_sourcefree_stock_circulation({'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,
                    'source_ref':'independent food distribution','at_world_clock':1,
                    'contracts':[allotment('workshop','home','workshop_steward',2,2.)]})['status'],'POSTED_SOURCEFREE')
                self.assertEqual(r.step('neighbor')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['material_claims'][:-1],old)
                self.assertEqual(w['material_claims'][-1]['food_production']['food_output_units'],2.)
                self.assertEqual(w['sites']['workshop']['stock'],2.);self.assertEqual(w['sites']['workshop']['food'],0.)
                self.assertEqual(w['sites']['home']['food'],2.)
                self.assertEqual(actual_shared_food_allotment(w,'food-allot',2)['food_units_delivered'],2.)
                self.assertEqual(food_production_contract(w,'workshop'),contract)
                bad=deepcopy(w);bad['posted_food_production_sources'][0]['spec']['at_world_clock']=0
                with self.assertRaises(ValueError):food_production_contract(bad,'workshop')
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                self.assertEqual(r.post_sourcefree_food_production(spec)['status'],'ALREADY_POSTED')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()


    def test_future_activation_and_actual_aggregate_food_production(self):
        from um_sorok_organism.parents import construct_parent
        from tests.test_convergence_adult_compression_entrance import service
        with TemporaryDirectory() as d:
            w=blank_world();w['sites']['home']['food']=0.
            w['sites']['workshop'].update(stock=4.,food=0.)
            svc=service();a=construct_parent('worker','Worker',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(w,[a,adult('resident','Resident','home')])
                contract={'id':'future-foodworks','source_ref':'explicit fictional conversion premise',
                    'controller':'workshop_steward','policy':FOOD_PRODUCTION_POLICY,'effective_from':2,
                    'units_per_work_beat':2.,'units_per_work_hour':.5}
                r.post_sourcefree_food_production({'policy':PROSPECTIVE_FOOD_PRODUCTION_POLICY,
                    'source_ref':contract['source_ref'],'location':'workshop','at_world_clock':0,'contract':contract})
                r.post_sourcefree_stock_circulation({'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,
                    'source_ref':'future independent allotment','at_world_clock':0,
                    'contracts':[allotment('workshop','home','workshop_steward',4,2.)]})
                before=r.ledger.world()[1];episodes=deepcopy(r.ledger.actor('worker')[1]['lived_genesis_episodes'])
                first=r.background(2,[],electing_actor_ids=['worker'])['period']
                w=r.ledger.world()[1]
                self.assertEqual(w['clock'],2);self.assertEqual(w['sites']['home']['food'],0.)
                self.assertEqual(w['sites']['workshop']['food'],0.)
                self.assertFalse(any('food_production' in q for q in w['wage_labor_periods']))
                self.assertIsNone(actual_shared_food_allotment(w,'food-allot',4))
                second=r.background(2,[],electing_actor_ids=['worker'])['period']
                w=r.ledger.world()[1];self.assertEqual(w['clock'],4)
                rows=[q['food_production'] for q in w['wage_labor_periods'] if 'food_production' in q]
                row,=rows;self.assertEqual(row['food_output_units'],2.)
                self.assertEqual(row['stock_input_consumed'],2.)
                self.assertEqual(w['sites']['home']['food'],2.)
                self.assertEqual(w['sites']['workshop']['food'],0.)
                self.assertEqual(actual_shared_food_allotment(w,'food-allot',4)['food_units_delivered'],2.)
                self.assertEqual(w['public_history'],before['public_history'])
                self.assertEqual(r.ledger.actor('worker')[1]['lived_genesis_episodes'],episodes)
                self.assertEqual(sum(w['accounts'].values()),sum(before['accounts'].values()))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_two_independent_project_free_meals_and_compressed_choices(self):
        from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
        from um_sorok_organism.routine_sources import ADULT_TRIAL_CLASS,adult_trial_course_options
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                stage={'choose':False,'elect':False}
                def policy(task,p):
                    if task=='actor_attempt':
                        rows=[q for q in p['practical_options'] if q['operation']=='EAT'
                              and q['project_id'] is None and not q.get('selected_self_meal_source')]
                        return {'task':task,'practical_option_id':rows[0]['option_id']} if stage['choose'] and rows else {'task':task,'action':'WAIT'}
                    if task=='prospective_course_election':
                        rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN'
                              and q['option']['operation']=='EAT' and q['option']['source_grade']==ADULT_TRIAL_CLASS
                              and q['option']['supply_origin']=='SHARED_SITE_FOOD' and q['option']['hours_per_active_day']==.5]
                        return {'task':task,'selected_option_ids':[rows[0]['option_id']] if stage['elect'] and rows else []}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=str(Path(d)/'life')
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w=blank_world();w['sites']['home']['food']=0.
                    w['sites']['market']={'stock':12.,'food':12.,'access':'public'}
                    people=[adult('m','M','home'),adult('t','T','home')]
                    for a in people:a['body']['nutrition']=.25
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('m',requested_action='EAT')['status'],'BLOCKED')
                    before=r.ledger.world()[1];actors=r.ledger.actors()
                    r.post_sourcefree_stock_circulation({'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,
                        'source_ref':'finite independent food provision','at_world_clock':1,
                        'contracts':[allotment('market','home',None,2,6.)]})
                    self.assertEqual(r.ledger.actors(),actors)
                    r.step('t',requested_action='WAIT')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],6.)
                    from um_sorok_organism.material_provisioning import feasible_shared_meal_after_allotment
                    from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
                    basis=feasible_shared_meal_after_allotment(w,r.ledger.actors(),'home','m',1,'food-allot',2,8)
                    self.assertIsNotNone(basis)
                    self.assertTrue(basis['not_prior_cause_specific_delivery_units_or_actor_motive_or_future_performance'])
                    self.assertIsNone(feasible_shared_meal_after_allotment(w,r.ledger.actors(),'home','t',1,'food-allot',2,8))
                    offer={'offer_id':'food-opening','at_world_clock':2,'location':'home','kind':'ordinary_contact',
                        'tags':['ordinary'],'description':'An ordinary occasion.','required_actor_locations':{},
                        'required_context':[{'kind':'ACTOR_FEASIBLE_SHARED_MEAL_AFTER_ALLOTMENT','actor_ref':'m',
                            'attempt_clock':1,'contract_ref':'food-allot','delivery_clock':2,'max_age':8}]}
                    prior=(r.ledger.world(),r.ledger.actors())
                    self.assertEqual(qualify_contingent_world_notice(w,prior[1],offer)['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),prior)
                    for aid in ('m','t'):
                        self.assertFalse([q for q in adult_trial_course_options(w,r.ledger.actor(aid)[1],2) if q['operation']=='EAT'])
                    from um_sorok_organism.constitution import actor_access
                    from um_sorok_organism.material_provisioning import present_shared_food_opening_after_allotment
                    for aid in ('m','t'):
                        a=r.ledger.actor(aid)[1]
                        self.assertTrue(present_shared_food_opening_after_allotment(w,a,'home'))
                        cues=actor_access(a,w).cues
                        self.assertEqual(len([q for q in cues if q['kind']=='present_shared_food']),1)
                        local=next(q for q in cues if q['kind']=='present_shared_food')
                        self.assertNotIn('food-allot',str(local));self.assertNotIn('market',str(local))
                        blind=deepcopy(a);blind['body']['sensor']=0.
                        self.assertFalse(present_shared_food_opening_after_allotment(w,blind,'home'))
                        depleted=deepcopy(w);depleted['sites']['home']['food']=0.
                        self.assertFalse(present_shared_food_opening_after_allotment(depleted,a,'home'))
                    stage['choose']=True
                    for aid in ('m','t'):
                        x=r.step(aid);self.assertEqual((x['attempt'],x['status']),('EAT','PERFORMED'))
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],4.)
                    episodes={}
                    for aid in ('m','t'):
                        a=r.ledger.actor(aid)[1];self.assertFalse(a['projects'])
                        episodes[aid]=deepcopy(a['lived_genesis_episodes'])
                        options=[q for q in adult_trial_course_options(w,a,2) if q['operation']=='EAT']
                        self.assertTrue(options)
                        self.assertTrue(all(q['project_ref'] is None and q['supply_origin']=='SHARED_SITE_FOOD' for q in options))
                    history=deepcopy(w['public_history']);stage['elect']=elect
                    r.background(2,[],electing_actor_ids=['m','t'])
                    w=r.ledger.world()[1];rows=w.get('material_self_meal_periods',[])
                    self.assertEqual(w['sites']['home']['food'],0. if elect else 4.)
                    if elect:self.assertIsNone(feasible_shared_meal_after_allotment(w,r.ledger.actors(),'home','m',1,'food-allot',2,8))
                    self.assertIsNone(feasible_shared_meal_after_allotment(w,r.ledger.actors(),'home','m',1,'food-allot',2,1))
                    self.assertEqual(w['sites']['market']['food'],6.)
                    self.assertEqual(w['sites']['market']['stock'],12.)
                    self.assertEqual(w['accounts'],before['accounts'])
                    self.assertEqual(w['relations'],before['relations'])
                    self.assertEqual(w['public_history'],history)
                    self.assertEqual(len(rows),2 if elect else 0)
                    if elect:
                        self.assertEqual({(q['giver'],q['recipient'],q['consumed_food_units']) for q in rows},{('m','m',2.),('t','t',2.)})
                        self.assertTrue(all(q['self_meal'] and q['no_individually_witnessed_meals'] for q in rows))
                    for aid in ('m','t'):
                        a=r.ledger.actor(aid)[1];self.assertFalse(a['projects']);self.assertEqual(a['lived_genesis_episodes'],episodes[aid])
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
