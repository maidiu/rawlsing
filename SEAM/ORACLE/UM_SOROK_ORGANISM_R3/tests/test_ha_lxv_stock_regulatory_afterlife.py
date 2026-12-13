"""HA LXV: actual ordinary non-wage production -> learned regulation -> new life.
Controlled semantic choices, not live discovery. The independent world owner
must settle every material period. Neither a report nor a method is performance.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.types import blank_world
from um_sorok_organism.semantics import ValidatingSemanticService, CallbackLLMProvider
from um_sorok_organism.organism import eligible
from um_sorok_organism.routine_sources import LIVED_CLASS
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.material_provisioning import (
    STOCK_KIND, STOCK_POLICY, actual_controllerless_stock_period)
from um_sorok_organism.prospective_course_statement import (
    notice_ref, statement_revision_standing)
from um_sorok_organism.historical_routine_reorganization import (
    method_standing, method_world_standing, _actual_course_receipt)
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import materialize


class StockRegulatoryAfterlife(unittest.TestCase):
    def arm(self, mode):
        ctl={'phase':'quiet','elect':None,'methods':[],'applications':[],'uses':[],'selected':[]}
        def model(task,p):
            if task=='adult_constructor':
                return {'task':task,'forms':[
                    {'id':'maker','kind':'PRACTICE','content':'Make ordinary useful things.',
                     'object':'making','cues':['work'],'enables':['WORK']},
                    {'id':'resting','kind':'PRACTICE','content':'Have time for my own bodily recovery.',
                     'object':'rest','cues':['rest'],'enables':['REST']}],
                    'projects':[{'id':'making','object':'make useful things','means':['WORK'],
                                 'priority':.5,'status':'active'},
                                {'id':'recovery','object':'own recovery','means':['REST'],
                                 'priority':.5,'status':'active'}],
                    'fictional_practice_periods':[{'past_period_ref':'former-work','operation':'WORK',
                        'location':'workshop','duration_days':120,'participation_fraction':.5}]}
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            if task=='prospective_course_election':
                options=[x['option'] for x in p['options'] if x['scope']=='ORDINARY_OWN'
                         and x['option']['operation']==ctl['elect']
                         and x['option'].get('source_grade',LIVED_CLASS)==LIVED_CLASS]
                return {'task':task,'selected_option_ids':[options[0]['option_id']] if options else []}
            phase=ctl['phase']
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if phase=='inspect' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK':
                        return {'task':task,'practical_option_id':q['option_id']}
                    if phase in ('work_train','form','use') and q['operation']=='WORK' and q.get('project_id')=='making':
                        return {'task':task,'practical_option_id':q['option_id']}
                    if phase in ('rest_train','descendant') and q['operation']=='REST' and q.get('project_id')=='recovery':
                        return {'task':task,'practical_option_id':q['option_id']}
                    if phase=='cold' and q['operation']=='REST' and q.get('project_id')=='new-recovery':
                        ctl['selected'].append(q);return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            cs=[]
            if phase in ('work_train','rest_train'):
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']==('WORK' if phase=='work_train' else 'REST'):
                        cs=[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                             'window_days':90,'hours_per_active_day':2.,
                             'provisional_exposure_fraction':1.}];break
            elif phase=='inspect' and mode!='decline_revision':
                for q in p.get('historically_possible_routine_revisions',[]):
                    b=q['basis']
                    if b['operation']=='REST' and b.get('own_course_statement_basis'):
                        cs=[{'kind':'REVISE_RECURRENT_ROUTINE','basis':b,'mode':'RESIZE',
                             'dose':{'hours_per_active_day':1.,'provisional_exposure_fraction':1.},
                             'interpretive_hypothesis':'Try a different organization of my ordinary time.'}];break
            elif phase=='form':
                ctl['methods']=deepcopy(p.get('historically_possible_regulatory_methods',[]))
                if ctl['methods'] and mode!='decline_method':
                    q=ctl['methods'][0]
                    cs=[{'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],
                         'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],
                         'future_operation':'WORK','recruitment_polarity':'APPROACH',
                         'method_meaning':'Reconsider the time I give to making things.'}]
            elif phase=='use':
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']=='WORK':
                        ctl['applications']=deepcopy(q.get('historically_available_regulatory_methods',[]))
                        if ctl['applications'] and mode!='decline_use':
                            cs=[{'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE',
                                 'dose':{'hours_per_active_day':1.,'provisional_exposure_fraction':1.},
                                 'regulatory_method_ref':ctl['applications'][0]['method_ref']}]
            elif phase=='descendant':
                ctl['uses']=deepcopy(p.get('historically_exercised_regulatory_method_sources',[]))
                if ctl['uses']:
                    q=ctl['uses'][0];e=p['experience']
                    sign=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_rest' and c.get('source_actor')=='a')
                    cs=[{'kind':'ADD_FORM','form':{'id':'new_recovery','kind':'PRACTICE',
                         'content':'Time for recovery can have value in its own right.','cues':['performed_rest'],
                         'enables':['REST'],'scope':{'locations':['workshop']},'access':'tacit'},
                         'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                            'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[q['method_ref']]},
                         'new_undertaking':{'id':'new-recovery','object':'recover in my own right',
                            'motive':'Make time for ordinary bodily life','means':['REST'],'priority':.8}}]
            return {'task':task,'candidates':cs}

        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model))
            a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller',None)
            w['institutions']={k:v for k,v in w['institutions'].items() if v.get('controls')!='workshop'}
            desk=notice_ref('workshop')
            site.update(access='public',stock=0.,stock_production_input=50.,
                ordinary_lived_course=LIVED_COURSE_POLICY,prospective_course_statement_notice_ref=desk,
                controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'fictional workshop means',
                    'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            w.setdefault('public_notices',[]).append({'id':desk,'location':'workshop','public':True,
                'origin_rule_ref':'workshop','public_text':'Own course statements.','public_terms':['own_course_inquiry']})
            r=ConstitutiveRuntime(db,semantic=svc)
            def actor():return r.ledger.actor('a')[1]
            def world():return r.ledger.world()[1]
            def routine(op):return next(x for p in actor()['projects'] for x in p.get('recurrent_routines',[]) if x['operation']==op)
            def step(phase,op):
                ctl['phase']=phase;out=r.step('a');ctl['phase']='quiet'
                self.assertEqual((out['attempt'],out['status']),(op,'PERFORMED'));return out
            def recover():
                for _ in range(6):
                    if eligible(actor()['body'],'WORK')[0]:return
                    self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                self.assertTrue(eligible(actor()['body'],'WORK')[0])
            def elect(op):
                ctl['elect']=op;result=r.background(2,[],electing_actor_ids=['a']);ctl['elect']=None
                return result['period']
            try:
                r.ledger.initialize(w,[a]);accounts=deepcopy(world()['accounts'])
                for _ in range(3):step('rest_train','REST')
                for _ in range(3):recover();step('work_train','WORK')
                self.assertTrue(routine('WORK')['controllerless_work_anchor'])
                elect('REST')
                if mode!='no_inspect':step('inspect','INSPECT')
                prior=routine('REST').get('revisions',[])
                positive=mode not in ('no_inspect','decline_revision')
                self.assertEqual(bool(prior),positive)
                if prior:self.assertTrue(statement_revision_standing(world(),actor(),prior[0]))
                recover()
                if mode!='no_local':
                    period=elect('WORK')
                    row=actual_controllerless_stock_period(world(),period['id'],routine('WORK')['id'])
                    self.assertIsNotNone(row);self.assertGreater(row['stock_units_produced'],0)
                    receipt=routine('WORK')['modeled_course_receipts'][-1]
                    self.assertTrue(_actual_course_receipt(world(),actor(),routine('WORK'),receipt))
                recover();step('form','WORK')
                offered=positive and mode!='no_local';formed=offered and mode!='decline_method'
                self.assertEqual(bool(ctl['methods']),offered)
                forms=[f for f in actor()['forms'].values() if f.get('routine_reorganization_basis')]
                self.assertEqual(bool(forms),formed)
                if formed:
                    method=forms[0];self.assertTrue(method_world_standing(world(),actor(),method))
                    origin=method['routine_reorganization_basis']['period_ref']
                    cut=deepcopy(world())
                    period0=next(x for x in cut['historical_periods'] if x['id']==origin)
                    refs=set(period0['controllerless_stock_period_refs'])
                    cut['controllerless_stock_periods']=[x for x in cut['controllerless_stock_periods'] if x['id'] not in refs]
                    self.assertTrue(method_standing(actor(),method))
                    self.assertFalse(method_world_standing(cut,actor(),method))
                    self.assertTrue(method_world_standing(world(),actor(),method))
                    # Sever the original WORK admission, not the later
                    # material result or the method's own later exercise.
                    bad_actor=deepcopy(actor())
                    anchor=routine('WORK')['basis']['exercises'][0]['event_ref']
                    bad_actor['evidence_paths']=[p for p in bad_actor['evidence_paths'] if p.get('event')!=anchor]
                    self.assertFalse(method_world_standing(world(),bad_actor,method))
                    self.assertTrue(method_world_standing(world(),actor(),method))
                snap=(world(),actor());r.close();r=ConstitutiveRuntime(db,semantic=svc)
                self.assertEqual((world(),actor()),snap)
                recover();step('use','WORK')
                applied=formed and mode!='decline_use';self.assertEqual(bool(ctl['applications']),formed)
                recover();period2=elect('WORK')
                own=routine('WORK')['modeled_course_receipts'][-1]
                self.assertEqual(own['period_ref'],period2['id'])
                self.assertEqual(own['own_modeled_hours'],2. if applied else 4.)
                self.assertTrue(_actual_course_receipt(world(),actor(),routine('WORK'),own))
                step('descendant','REST')
                self.assertEqual(bool(ctl['uses']),applied)
                self.assertEqual('new_recovery' in actor()['forms'],applied)
                if applied:
                    f=actor()['forms']['new_recovery']
                    self.assertTrue(historical_form_standing(materialize(actor(),world()),f))
                    cut=deepcopy(world())
                    pp=next(x for x in cut['historical_periods'] if x['id']==period2['id'])
                    pp['routine_revision_material_applications']=[]
                    self.assertTrue(method_world_standing(cut,actor(),method))
                    self.assertFalse(historical_form_standing(materialize(actor(),cut),f))
                self.assertEqual(world()['accounts'],accounts)
                self.assertFalse(world().get('wage_labor_periods'))
                self.assertTrue(r.verify()['valid'])
                snap=(world(),actor());r.close();r=ConstitutiveRuntime(db,semantic=svc)
                self.assertEqual((world(),actor()),snap)
                step('cold','REST' if applied else 'WAIT')
                self.assertEqual(bool(ctl['selected']),applied)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_nonwage_productive_life_recursively_generates_own_powers(self):
        for mode in ('positive','no_inspect','decline_revision','no_local','decline_method','decline_use'):
            with self.subTest(mode=mode):self.arm(mode)
