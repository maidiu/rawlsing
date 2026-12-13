"""H285–289 controllerless stock production through the actual material and period owners."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_convergence_adult_compression_entrance import service
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,resolve_actor_period_course
from um_sorok_organism.material_provisioning import STOCK_KIND,STOCK_POLICY,actual_controllerless_stock_period
from um_sorok_organism.routine_sources import adult_trial_course_options

class ControllerlessStock(unittest.TestCase):
    def test_actual_detailed_conversion_no_wages_and_finite_means(self):
        with TemporaryDirectory() as d:
            svc=service();a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
            w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
            site.update(access='public',stock=0.,stock_production_input=3.,
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded fictional material conversion',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(w,[a]);before=r.ledger.world()[1]
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('parent',requested_action='WORK')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertFalse(w.get('wage_labor_periods'))
                self.assertEqual(len(w['controllerless_stock_history']),2)
                self.assertFalse(adult_trial_course_options(w,r.ledger.actor('parent')[1],2))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()


def elected_service(elect=True,recurrent=False):
    def callback(task,p):
        if task=='adult_constructor':
            return {'task':task,'forms':[{'id':'f','kind':'PRACTICE','content':'Ordinary work',
                'object':'work','cues':['work'],'enables':['WORK']}],
                'projects':[{'id':'p','object':'ordinary work','means':['WORK'],'priority':.5,'status':'active'}],
                'fictional_practice_periods':[{'past_period_ref':'former-work','operation':'WORK',
                    'location':'workshop','duration_days':120,'participation_fraction':.5}]}
        if task=='actor_attempt':
            rows=[q for q in p['practical_options'] if q.get('operation')=='WORK' and q.get('project_id')=='p']
            return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
        if task=='prospective_course_election':
            rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN'
                  and q['option']['kind']==STOCK_KIND and q['option']['hours_per_active_day']==2.]
            return {'task':task,'selected_option_ids':[rows[0]['option_id']] if elect and rows else []}
        if task=='development':
            if recurrent:
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('controllerless_work_anchor'):
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                            'window_days':10,'hours_per_active_day':2.,'provisional_exposure_fraction':1.}]}
            return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'An ordinary day.'}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(callback))


class ControllerlessStockPeriod(unittest.TestCase):
    def test_elected_two_worker_same_pool_and_decline(self):
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                svc=elected_service(elect);db=str(Path(d)/'life')
                people=[construct_parent(a,a,{'answers':{'q':'yes'}},svc) for a in ('a','b')]
                for a in people:a['location']='workshop'
                w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
                w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
                site.update(access='public',stock=0.,stock_production_input=6.,
                    ordinary_lived_course=LIVED_COURSE_POLICY,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded fictional material conversion',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,people)
                    for aid in ('a','b'):
                        out=r.step(aid)
                        self.assertEqual((out['attempt'],out['status']),('WORK','PERFORMED'))
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],4.)
                    self.assertEqual(w['sites']['workshop']['stock_production_input'],2.)
                    before=deepcopy(w['public_history']);accounts=deepcopy(w['accounts'])
                    actors=r.ledger.actors();episodes={a:deepcopy(q['lived_genesis_episodes']) for a,q in actors.items()}
                    for aid,actor in actors.items():
                        offers=[q for q in adult_trial_course_options(w,actor,2) if q['kind']==STOCK_KIND]
                        self.assertEqual(len(offers),3)
                        self.assertTrue(all(q['adult_trial_basis']['kind']=='ONE_ACTUAL_OWN_EXERCISE_NOT_RECURRENT_ROUTINE' for q in offers))
                        old=deepcopy(actor)
                        for path in old['evidence_paths']:path.pop('routine_exercise_analytic_only',None)
                        self.assertEqual(len([q for q in adult_trial_course_options(w,old,2) if q['kind']==STOCK_KIND]),3)
                        bad=deepcopy(w);bad['institutions']['new-controller']={'controls':'workshop'}
                        self.assertFalse([q for q in adult_trial_course_options(bad,actor,2) if q['kind']==STOCK_KIND])
                    result=r.background(2,[],electing_actor_ids=['a','b'])
                    w=r.ledger.world()[1];period=result['period']
                    self.assertEqual(w['accounts'],accounts);self.assertEqual(w['public_history'],before)
                    self.assertFalse(w.get('wage_labor_periods'))
                    self.assertEqual(w['sites']['workshop']['stock'],6. if elect else 4.)
                    self.assertEqual(w['sites']['workshop']['stock_production_input'],0. if elect else 2.)
                    self.assertEqual(len(period.get('controllerless_stock_period_refs',[])),2 if elect else 0)
                    for a in ('a','b'):
                        self.assertEqual(r.ledger.actor(a)[1]['lived_genesis_episodes'],episodes[a])
                        if not elect:continue
                        q=next(p for p in period['processes'] if p.get('actor')==a)
                        row=actual_controllerless_stock_period(w,period['id'],q['source_ref'])
                        self.assertIsNotNone(row);self.assertEqual(row['worker'],a)
                        self.assertEqual(row['modeled_labor_hours'],4.)
                        self.assertEqual(row['stock_units_produced'],1.)
                        course=resolve_actor_period_course(w,period['id'],a)
                        self.assertIsNotNone(course)
                        bad=deepcopy(w)
                        bad['controllerless_stock_history'][-1]['claims'].pop()
                        self.assertIsNone(actual_controllerless_stock_period(bad,period['id'],q['source_ref']))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()


class RecurrentControllerlessStock(unittest.TestCase):
    def test_three_actual_anchors_optional_own_course_and_private_statement(self):
        from um_sorok_organism.routine_sources import LIVED_CLASS
        from um_sorok_organism.prospective_course_statement import notice_ref,own_course_rows
        with TemporaryDirectory() as d:
            svc=elected_service(recurrent=True);db=str(Path(d)/'life')
            a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
            w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
            site.update(access='public',stock=0.,stock_production_input=8.,
                ordinary_lived_course=LIVED_COURSE_POLICY,
                prospective_course_statement_notice_ref=notice_ref('workshop'),
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded fictional material conversion',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a])
                for i in range(3):
                    self.assertEqual((r.step('a')['status']),'PERFORMED')
                    w=r.ledger.world()[1]
                    self.assertEqual(len(w['routine_source_registry']),int(i==2))
                source,=w['routine_source_registry'].values()
                self.assertEqual((source['kind'],source['evidence_class']),(STOCK_KIND,LIVED_CLASS))
                self.assertEqual(len(source['controllerless_work_anchors']),3)
                # Actual recovery between detailed work and compressed work.
                from um_sorok_organism.organism import eligible
                for _ in range(3):
                    if eligible(r.ledger.actor('a')[1]['body'],'WORK')[0]:break
                    self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                self.assertTrue(eligible(r.ledger.actor('a')[1]['body'],'WORK')[0])
                w=r.ledger.world()[1]
                before=deepcopy(w['public_history']);accounts=deepcopy(w['accounts'])
                period=r.background(2,[],electing_actor_ids=['a'])['period']
                w=r.ledger.world()[1];row=actual_controllerless_stock_period(w,period['id'],source['id'])
                self.assertIsNotNone(row,repr(period))
                self.assertEqual(row['stock_units_produced'],2.)
                self.assertEqual(w['sites']['workshop']['stock'],8.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertEqual(w['public_history'],before);self.assertEqual(w['accounts'],accounts)
                course,=own_course_rows(w,'a','workshop',w['clock'])
                self.assertEqual(course['own_material_delivery'],{'stock_units_produced':2.,'requested_stock_units':2.})
                self.assertFalse(own_course_rows(w,'foreign','workshop',w['clock']))
                # HA LXIII: rejoin the existing actor-local retained course
                # to the exact independently settled stock owner, not wages.
                from um_sorok_organism.historical_routine_reorganization import _actual_course_receipt
                actor=r.ledger.actor('a')[1]
                routine=next(x for p in actor['projects'] for x in p.get('recurrent_routines',[])
                             if x['id']==source['id'])
                receipt=next(x for x in routine['modeled_course_receipts'] if x['period_ref']==period['id'])
                self.assertTrue(_actual_course_receipt(w,actor,routine,receipt))
                wrong=deepcopy(receipt);wrong['own_stock_production_model']=3.
                self.assertFalse(_actual_course_receipt(w,actor,routine,wrong))
                wrong=deepcopy(receipt);wrong['own_aggregate_effect_refs']=['forged-wage-ref']
                self.assertFalse(_actual_course_receipt(w,actor,routine,wrong))
                cut=deepcopy(w);cut['controllerless_stock_history']=[]
                self.assertFalse(_actual_course_receipt(cut,actor,routine,receipt))
                self.assertTrue(_actual_course_receipt(w,actor,routine,receipt))
                # A valid objective output is not itself the actor's own
                # founding exercise. Preserve the material result even when
                # the actor-local founding path is severed.
                anchor=source['controllerless_work_anchors'][0]
                missing=deepcopy(actor)
                missing['evidence_paths']=[p for p in missing['evidence_paths']
                                           if p.get('event')!=anchor['event_ref']]
                self.assertEqual(actual_controllerless_stock_period(w,period['id'],source['id']),row)
                self.assertFalse(_actual_course_receipt(w,missing,routine,receipt))
                wrong=deepcopy(w)
                wrong['routine_source_registry'][source['id']]['controllerless_work_anchors'][0]['path_digest']='forged'
                self.assertFalse(_actual_course_receipt(wrong,actor,routine,receipt))
                self.assertTrue(_actual_course_receipt(w,actor,routine,receipt))
                # Actual later finite shortfall: election remains its own
                # aggregate time claim, not material success or wages.
                period2=r.background(2,[],electing_actor_ids=['a'])['period'];w=r.ledger.world()[1]
                row2=actual_controllerless_stock_period(w,period2['id'],source['id'])
                self.assertEqual(row2['stock_units_produced'],0.)
                self.assertEqual(row2['requested_stock_units'],2.)
                actor=r.ledger.actor('a')[1]
                routine=next(x for p in actor['projects'] for x in p.get('recurrent_routines',[])
                             if x['id']==source['id'])
                receipt2=next(x for x in routine['modeled_course_receipts'] if x['period_ref']==period2['id'])
                self.assertFalse(_actual_course_receipt(w,actor,routine,receipt2))
                self.assertTrue(_actual_course_receipt(w,actor,routine,receipt))
                self.assertEqual(own_course_rows(w,'a','workshop',w['clock'])[-1]['own_material_delivery'],
                    {'stock_units_produced':0.,'requested_stock_units':2.})
                self.assertEqual(actual_controllerless_stock_period(w,period['id'],source['id']),row)
                self.assertFalse(w.get('wage_labor_periods'))
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()


class IndependentInputGrant(unittest.TestCase):
    def test_boundary_grant_competes_with_sale_and_only_enables_later_production(self):
        from um_sorok_organism.material_provisioning import SUPPLY_GRANT_POLICY,SUPPLY_POLICY,institutional_supply_contracts,settle_institutional_supply
        with TemporaryDirectory() as d:
            svc=elected_service();db=str(Path(d)/'life')
            a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
            w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
            site.update(access='public',stock=0.,stock_production_input=2.,
                ordinary_lived_course=LIVED_COURSE_POLICY,
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded conversion',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            w['sites']['hall']['stock']=2.
            w['sites']['market']={'stock':0.,'controller':'merchant','access':'public'}
            w['institutions']['merchant']={'controls':'market'}
            w['accounts']['merchant']=2.
            w['accounts']['hall_board']=0.
            base={'source_ref':'independent institutional premise','supplier_site':'hall','supplier':'hall_board',
                  'commodity':'stock','first_due':3,'last_due':3,'interval':1,'units_per_delivery':2.}
            w['institutional_supply_contracts']=[
                dict(base,id='grant',policy=SUPPLY_GRANT_POLICY,buyer_site='workshop',buyer=None,unit_price=0.),
                dict(base,id='sale',policy=SUPPLY_POLICY,buyer_site='market',buyer='merchant',unit_price=1.)]
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a])
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],1)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                before=deepcopy(w['public_history'])
                period=r.background(2,[],electing_actor_ids=['a'])['period']
                w=r.ledger.world()[1]
                rows={q['contract_ref']:q for q in w['institutional_supply_history']}
                grant=rows['grant'];sale=rows['sale']
                self.assertEqual((grant['delivered_units'],sale['delivered_units']),(1.,1.))
                self.assertEqual(grant['paid'],0.);self.assertNotIn('buyer_opening_cash',grant)
                self.assertEqual((w['accounts']['merchant'],w['accounts']['hall_board']),(1.,1.))
                self.assertEqual(w['sites']['hall']['stock'],0.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],1.)
                self.assertEqual(w['sites']['workshop']['stock'],2.)
                q=next(p for p in period['processes'] if p.get('actor')=='a')
                row=actual_controllerless_stock_period(w,period['id'],q['source_ref'])
                self.assertEqual(row['stock_units_produced'],0.)
                self.assertEqual(set(period['institutional_supply_boundary_refs']),{grant['id'],sale['id']})
                institutional_supply_contracts(w)
                replay=deepcopy(w);settle_institutional_supply(replay);self.assertEqual(replay,w)
                bad=deepcopy(w);bad['institutional_supply_history'][0]['delivered_units']=2.
                with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                period2=r.background(2,[],electing_actor_ids=['a'])['period'];w=r.ledger.world()[1]
                q2=next(p for p in period2['processes'] if p.get('actor')=='a')
                self.assertEqual(actual_controllerless_stock_period(w,period2['id'],q2['source_ref'])['stock_units_produced'],1.)
                self.assertEqual(actual_controllerless_stock_period(w,period['id'],q['source_ref']),row)
                self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertFalse(w.get('wage_labor_periods'));self.assertEqual(w['public_history'],before)
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
