"""Sourcefree nutrition-conditioned aggregate learning in the same ordinary life."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.ordinary_life import NUTRITION_SUPPORT_GRADE, resolve_plural_practice_application, passage
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.types import blank_world, adult, newborn
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_early_ordinary_practice_r66 as early
import test_h12_m2_distributed_practice as plural

MODEL={'grade':NUTRITION_SUPPORT_GRADE,'source_ref':'fiction:bounded-learning-nutrition', 'minimum_nutrition':.25}

class NourishedContinuation(unittest.TestCase):
    def runtime(self,db,stage):
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                aid=p['actor']['id'];op=stage.get(aid,'WAIT')
                if aid=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':op}
                options=[o for o in p.get('practical_options',[]) if o.get('operation')==op and o.get('project_id')]
                if op=='FEED':options=[o for o in options if o.get('world_request',{}).get('addressed_party_ref')=='nadia']
                if op=='SING':options=[o for o in options if not o.get('invited_actor_refs')]
                return {'task':task,'practical_option_id':options[0]['option_id']} if options else {'task':task,'action':op}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if stage.get('acquire',True) and p['actor']['id']=='nadia' and q['basis']['operation']=='SING':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def policy_spec(self,deny_from=None,minimum=.25):
        rules=[] if deny_from is None else [{'id':'closed-practice','operation':'SING','location':'home','source_ref':'fiction:closed-practice','all_of':[{'kind':'CURRENT_SITE','equals':'workshop'}],'effective_from':deny_from,'effective_until':None}]
        return {'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':MODEL['source_ref'],'positions':[],'rules':rules,'practice_nutrition_support':{'home':{**MODEL,'minimum_nutrition':minimum}}}

    def policy(self,rt,deny_from=None,minimum=.25):
        # Explicit new fictional setting premise, not an actor/LLM output.
        # Use the existing ledger source seal and world-only authored event.
        v,w=rt.ledger.world();spec=self.policy_spec(deny_from,minimum);rt.ledger.seal_source(MODEL['source_ref'],'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
        v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
        rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_SITE_CONDITION',None,{'source_ref':MODEL['source_ref'],'not_actor_experience':True})

    def food_care(self,rt,days=2):
        w=rt.ledger.world()[1];start=w['clock'];rows=[]
        for kind,hours in [('QUALIFIED_MATERIAL_FEEDING',2.),('QUALIFIED_REPRODUCTIVE_CARE',2.)]:
            ref=rt.register_historical_routine_source({'kind':kind,'actor':'mother','location':'home','start_clock':start,'end_clock':start+days,'max_hours_per_active_day':hours,'description':'Explicit finite caregiver course'})['source_ref']
            row={'kind':kind,'actor':'mother','recipient':'nadia','location':'home','source_ref':ref,'hours_per_active_day':hours,'provisional_exposure_fraction':1.}
            if kind=='QUALIFIED_MATERIAL_FEEDING':row.update(supply_origin='SHARED_SITE_FOOD',food_units_per_active_day=2.)
            rows.append(row)
        return rows

    def sing_rows(self,rt):
        return [{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(rt.ledger.world()[1]) if p['actor']=='nadia' and p.get('operation')=='SING']

    def actual_child_arm(self,db,feed,acquire=True,deny=False):
        # Reuse the complete antecedent/birth/vocal/private-history course.
        early.EarlyOrdinaryPractice().productive_ordinary_arm(db,True,transfer=True,affect=True,private=True,antecedent=True)
        stage={'nadia':'SING','mother':'FEED','acquire':acquire};rt=self.runtime(db,stage)
        try:
            a=rt.ledger.actor('nadia')[1];self.assertLess(a['body']['nutrition'],.05);projects={p['id'] for p in a['projects']}
            self.policy(rt,rt.ledger.world()[1]['clock']+11 if deny else None)
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            # Independent actual adult choice, actual material unit per feed.
            self.assertEqual(rt.step('mother',requested_action='EAT')['status'],'PERFORMED')
            self.assertEqual(rt.step('father',requested_action='REST')['status'],'PERFORMED')
            wage_before=rt.ledger.world()[1]['accounts']['father'];stage['father']='WORK'
            work=rt.step('father');self.assertEqual((work['attempt'],work['status']),('WORK','PERFORMED'))
            self.assertGreater(rt.ledger.world()[1]['accounts']['father'],wage_before)
            before=rt.ledger.world()[1]['sites']['home']['food']
            stage['mother']='FEED' if feed else 'WAIT'
            for _ in range(4):
                r=rt.step('nadia',requested_action='SIGNAL',target='mother')
                self.assertIn(r['coactor'],('FEED',) if feed else (None,'WAIT'))
            self.assertEqual(rt.ledger.world()[1]['sites']['home']['food'],before-(4 if feed else 0))
            for _ in range(3):
                r=rt.step('nadia');self.assertEqual((r['attempt'],r['status']),('SING','PERFORMED'))
            self.assertEqual(len(self.sing_rows(rt)),int(acquire))
            # Independently settled actual material/care envelope, never a
            # guarantee of daily voluntary feeding or learning.
            rows=self.food_care(rt)+self.sing_rows(rt)
            prior=rt.ledger.actor('nadia')[1]['body']['nutrition'];p=rt.background(2,rows)['period'];w=rt.ledger.world()[1]
            child=rt.ledger.actor('nadia')[1]
            self.assertEqual({x['id'] for x in child['projects']},projects)
            self.assertEqual(len(p['care_period_refs']),1);self.assertEqual(len(p['material_feeding_period_refs']),1)
            self.assertEqual(w['material_provisioning_periods'][-1]['consumed_food_units'],4.)
            self.assertGreater(child['body']['nutrition'],prior)
            self.assertEqual(len(p['supported_practice_doses']),int(acquire and not deny))
            if deny:
                self.assertEqual(len(p['structurally_withheld_processes']),1)
                self.assertEqual(len(self.sing_rows(rt)),1)
            if acquire and not deny:
                dose=p['supported_practice_doses'][0];self.assertEqual(dose['supported_hours'],2. if feed else 0.)
                self.assertEqual(dose['required_nutrition_support'][0]['coverage'],float(feed))
                self.assertEqual(bool(dose.get('actual_practice_exposure_ref')),feed)
            print('H19 child arm',dict(feed=feed,acquire=acquire,deny=deny,nutrition_before=prior,nutrition_after=child['body']['nutrition'],rest=child['body']['rest'],wage=w['accounts']['father'],supported_hours=[d['supported_hours'] for d in p['supported_practice_doses']]),flush=True)
            snapshot=(w,rt.ledger.actors());self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=self.runtime(db,stage)
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),snapshot)
            if feed and acquire and not deny:
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_child_history_food_and_nonformation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.actual_child_arm(p/'fed',True);self.actual_child_arm(p/'not-fed',False);self.actual_child_arm(p/'abstain',True,False);self.actual_child_arm(p/'denied',True,True,True)

    def test_end_provision_not_retroactive_and_next_course(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'db',{'nadia':'SIGNAL'})
            try:
                w=blank_world();admit_authored_structural_history(w,{'nadia','mother'},self.policy_spec())
                n=newborn('nadia','Nadia');n['body']['nutrition']=.20
                m=adult('mother','Mother');m['projects']=[{'id':'care','object':'care','means':['CARE','FEED'],'status':'active'}]
                rt.ledger.initialize(w,[n,m]);self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                fix=early.EarlyOrdinaryPractice();ref=fix.anchor(rt,'SIGNAL');source=fix.source(rt,'SIGNAL',ref,10)
                rows=self.food_care(rt)+[source];p=rt.background(2,rows)['period'];d=p['supported_practice_doses'][0]
                self.assertEqual(d['supported_hours'],0.);self.assertGreater(d['required_nutrition_support'][0]['nutrition_after_actual_period_provision'],.25)
                self.assertEqual(p['qualified_aggregate_practice_refs'],[])
                q=rt.background(2,[source])['period'];self.assertEqual(q['supported_practice_doses'][0]['supported_hours'],2.);self.assertEqual(len(q['qualified_aggregate_practice_refs']),1)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_plural_nutrition_support_independent_bearers(self):
        with tempfile.TemporaryDirectory() as d:
            rt=plural.DistributedPractice().runtime(Path(d)/'db')
            try:
                plural.DistributedPractice().establish(rt)
                # New explicitly authored site condition; no actor body writes.
                self.policy(rt,minimum=.65)
                for _ in range(7):self.assertEqual(rt.step('b')['attempt'],'WAIT')
                self.assertLess(rt.ledger.actor('b')[1]['body']['nutrition'],.65)
                self.assertTrue(all(a['body']['nutrition']>.65 for aid,a in rt.ledger.actors().items() if aid!='b'))
                w=rt.ledger.world()[1]
                rows=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(w)]
                p=rt.background(1,rows)['period'];w=rt.ledger.world()[1]
                for dose in p['supported_practice_doses']:
                    self.assertEqual(len(dose['required_nutrition_support']),3)
                    application=resolve_plural_practice_application(w,p['id'],dose['source_ref'])
                    self.assertEqual(application['own_supported_hours'],0. if 'b' in application['roster'] else 4.)
                self.assertEqual(rt.step('b',requested_action='EAT')['status'],'PERFORMED')
                q=rt.background(1,rows)['period'];w=rt.ledger.world()[1]
                self.assertTrue(all(d['supported_hours']==4. for d in q['supported_practice_doses']))
                self.assertEqual(len(q['supported_practice_doses']),6)
                for dose in p['supported_practice_doses']:
                    a=resolve_plural_practice_application(w,p['id'],dose['source_ref']);self.assertEqual(a['own_supported_hours'],0. if 'b' in a['roster'] else 4.)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_authoring_and_source_severance(self):
        w=blank_world();initial=deepcopy(w)
        for model in (None,{**MODEL,'minimum_nutrition':float('nan')},{**MODEL,'minimum_nutrition':True},{**MODEL,'grade':'NATIVE'}):
            spec=self.policy_spec();spec['practice_nutrition_support']['home']=model
            with self.assertRaises(ValueError):admit_authored_structural_history(w,{'nadia'},spec)
            self.assertEqual(w,initial)
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'db',{'nadia':'SIGNAL'})
            try:
                w=blank_world();admit_authored_structural_history(w,{'nadia'},self.policy_spec(minimum=.10))
                rt.ledger.initialize(w,[newborn('nadia','Nadia')]);rt.step('nadia')
                fix=early.EarlyOrdinaryPractice();row=fix.source(rt,'SIGNAL',fix.anchor(rt,'SIGNAL'),1000)
                world=rt.ledger.world()[1];actors=rt.ledger.actors()
                for mode in ('changed','removed','unbound'):
                    bad=deepcopy(world)
                    if mode=='changed':bad['sites']['home']['practice_nutrition_support']['minimum_nutrition']=.9
                    elif mode=='removed':del bad['sites']['home']['practice_nutrition_support']
                    else:del bad['structural_history_origin']['practice_nutrition_support']
                    before=deepcopy((bad,actors))
                    with self.assertRaisesRegex(ValueError,'PRACTICE_NUTRITION_MODEL_SOURCE_DIVERGENCE'):passage(bad,actors,2,[row])
                    self.assertEqual((bad,actors),before)
                # Inherited .12 floor cannot warrant nourishment across a very
                # long unsupported interval. No new age-based practice granted.
                p=rt.background(1000,[row])['period'];r=p['supported_practice_doses'][0]['required_nutrition_support'][0]
                self.assertEqual(r['nutrition_after_coarse_decay_before_provision'],.12)
                self.assertEqual(r['unclamped_no_provision_bound_model'],0.)
                self.assertEqual(p['supported_practice_doses'][0]['supported_hours'],0.)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
