"""A child's changed dependency is not the caregiver's new purpose.
An already acquired practical facility and new material encounter may become
an independently invested object through distinct trial and later uptake.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.practical_powers import active_repair_technique
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.development import InvalidDevelopment
import test_h11_m2_reproductive_dependency as m2

class IndependentDirection(unittest.TestCase):
    def arm(self,db,mode='formed',policy=True):
        state={'stage':'wait','target':None,'offers':0,'takeups':0,'trials':0}
        def model(task,p):
            aid=p.get('actor',{}).get('id');stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='nadia':
                    rows=[o for o in p['practical_options'] if o.get('project_id')=='own-meals' and o['operation']=='EAT' and o.get('selected_self_meal_source')=='GIVER_HELD_FOOD']
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='mother':
                    if stage=='care':
                        rows=[o for o in p['practical_options'] if o['operation']=='CARE' and o.get('project_id')=='care']
                        self.assertTrue(rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if stage in ('repair','inspect','later'):
                        op='INSPECT' if stage=='inspect' else 'REPAIR'
                        rows=[o for o in p['practical_options'] if o['operation']==op and o.get('project_id') is None
                              and o['world_request'].get('material_object_ref')==state['target'] and o.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                        self.assertEqual(len(rows),1,(stage,state['target'],p['practical_options']));return {'task':task,'practical_option_id':rows[0]['option_id']}
                    if stage=='trial':
                        rows=[t for t in p.get('possible_end_trials',[]) if t['operation']=='INSPECT' and t.get('source_material_object_ref')==state['target']]
                        if rows:
                            self.assertEqual(len(rows),1);state['trials']+=1;return {'task':task,'action':'INSPECT','possible_end_trial_id':rows[0]['trial_id']}
                    if stage=='future':
                        rows=[o for o in p['practical_options'] if o['operation']=='REPAIR' and str(o.get('project_id','')).startswith('emergent_project_')]
                        if rows:
                            self.assertEqual(len(rows),1,(stage,state['target'],p['practical_options']));return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='nadia':
                    for o in p.get('historically_possible_recurrent_routines',[]):
                        if o['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':o['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                if aid=='mother':
                    if stage=='repair' and mode!='no_facility':return {'task':task,'candidates':p.get('historically_possible_repair_techniques',[])}
                    if stage=='inspect':
                        offers=p.get('historically_possible_independent_directions',[]);state['offers']+=len(offers)
                        if offers and mode!='abstain':
                            self.assertEqual(len(offers),1);o=offers[0];b=deepcopy(o['incidental_object_end_basis'])
                            self.assertNotIn('released_effort_hours',str(b));self.assertNotIn('GIVER_HELD_FOOD',str(b))
                            if mode=='forged':b['care_witness_ref']='fabricated'
                            return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Restore this object for my own material practice.',
                                'possible_means':['INSPECT','REPAIR'],'cue_terms':['material_object'],'origin_material_object_ref':o['world_material_object_ref'],
                                'perceived_cue_ref':o['source_cue_ref'],'incidental_object_end_basis':b}]}
                    if stage=='later':
                        rows=[o for o in p.get('historically_possible_incidental_takeup',[]) if o.get('historical_direction_basis_ref')]
                        state['takeups']+=len(rows)
                        if rows and mode!='no_takeup':
                            self.assertEqual(len(rows),1);o=rows[0]
                            return {'task':task,'candidates':[{'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':o['possible_end_ref'],
                                'later_perceived_cue_ref':o['later_perceived_cue_ref'],'incidental_takeup_basis':o,'means':['REPAIR']}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        def open_rt():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=open_rt()
        def rest():
            state['stage']='wait';rt.step('mother',requested_action='REST')
        try:
            w=blank_world();w['sites']['home']['stock']=9 if mode=='material_limit' else 40;w['holdings']={'nadia':{'food':13},'mother':{'food':20}}
            a=adult('mother','Mother');a['body']['rest']=.95;a['projects']=[{'id':'care','object':'care','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}, {'id':'repair_training','object':'ordinary maintenance','means':['REPAIR'],'status':'active'}]
            n=newborn('nadia','Nadia');n['age_days']=365;n['projects']=[{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'}]
            rt.ledger.initialize(w,[a,n,adult('other','Other')])
            src=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'mother','location':'home','start_clock':0,'end_clock':7,'max_hours_per_active_day':3,'description':'modeled material practice'})
            rt.background(7,processes=[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'mother','location':'home','source_ref':src['source_ref'],'hours_per_active_day':3,'provisional_exposure_fraction':1.,'operation':'REPAIR','mode':'SOLO_COMPONENT_PRACTICE'}])
            for _ in range(2):
                rest();before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('mother',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                ref=(set(rt.ledger.world()[1]['material_objects'])-before).pop();rest();state.update(stage='repair',target=ref)
                self.assertEqual(rt.step('mother')['status'],'PERFORMED')
            self.assertEqual(bool(active_repair_technique(rt.ledger.actor('mother')[1],'home')),mode!='no_facility')
            rest();state['stage']='care'
            res=rt.step('mother',requested_action='CARE',target='nadia') if mode=='injected_care' else rt.step('mother');self.assertEqual(res['status'],'PERFORMED')
            state['stage']='wait'
            for _ in range(3):self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            rt.background(10,m2.ReproductiveDependency().processes(rt,policy=policy))
            w=rt.ledger.world()[1];allocation=w['historical_time_allocations'][-1];self.assertEqual(allocation['actor_hour_claims_per_day']['mother'],6.)
            self.assertEqual(w['material_provisioning_periods'][-1]['consumed_food_units'],0 if policy else 10)
            reserve=rt.ledger.actor('mother')[1]['body']['rest'];self.assertEqual(rt.snapshot('mother')['possible_ends'],[])
            # A new independent object arises in a later real encounter, not in the period audit.
            rest();before=set(rt.ledger.world()[1]['material_objects']);self.assertEqual(rt.step('other',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
            obj=(set(rt.ledger.world()[1]['material_objects'])-before).pop();state.update(stage='inspect',target=obj)
            old=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forged':
                with self.assertRaises(InvalidDevelopment):rt.step('mother')
                self.assertEqual(old,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return reserve
            self.assertEqual(rt.step('mother')['status'],'PERFORMED')
            eligible=mode not in ('injected_care','no_facility');self.assertEqual(state['offers'],int(eligible));formed=eligible and mode!='abstain'
            self.assertEqual(len(rt.snapshot('mother')['possible_ends']),int(formed))
            rt.close();rt=open_rt();state['stage']='trial' if mode!='no_trial' else 'wait';r=rt.step('mother')
            tried=formed and mode!='no_trial';self.assertEqual(r['attempt'],'INSPECT' if tried else 'WAIT')
            self.assertEqual(state['trials'],int(tried));self.assertFalse(any(p.get('possible_end_ref') for p in rt.snapshot('mother')['projects']))
            rest();state['stage']='later';r=rt.step('mother');self.assertEqual((r['attempt'],r['status']),('REPAIR','PERFORMED'))
            self.assertEqual(state['takeups'],int(tried));taken=tried and mode!='no_takeup'
            a=rt.ledger.actor('mother')[1];projects=[p for p in a['projects'] if p.get('possible_end_ref')];self.assertEqual(len(projects),int(taken))
            if taken:
                p=projects[0];b=a['possible_ends'][0]['incidental_object_end_basis'];world=rt.ledger.world()[1]
                def options(actor):return [o for x in compose(materialize(actor,world),actor_access(actor,world)).candidate_actions for o in x.get('practical_alternatives',[]) if o.get('project_id')==p['id']]
                self.assertTrue(options(a))
                for field in ('evidence_paths','participation_history','object_encounters'):
                    bad=deepcopy(a);bad[field]=[];self.assertFalse(options(bad),field)
                bad=deepcopy(a);bad['evidence_paths']=[r for r in bad['evidence_paths'] if (r.get('witnessed_autonomy_basis_analytic_only') or {}).get('id')!=b['care_witness_ref']];self.assertFalse(options(bad))
                bad=deepcopy(a);next(x for x in bad['projects'] if x['id']==p['id']).pop('incidental_takeup_basis');self.assertFalse(options(bad))
                self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                state['stage']='future';self.assertEqual(rt.step('mother')['attempt'],'WAIT')
                self.assertTrue(any(x['id']==p['id'] for x in rt.snapshot('mother')['projects']))
                self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            rest();rt.close();rt=open_rt();state['stage']='future';world=rt.ledger.world()[1];before=world['material_objects'][obj]['condition'];stock=world['sites']['home']['stock'];r=rt.step('mother')
            after=rt.ledger.world()[1]
            if mode=='material_limit':
                self.assertEqual(stock,0);self.assertTrue((r['attempt']=='REPAIR' and r['status']=='BLOCKED') or r['attempt']=='WAIT')
                self.assertTrue(any(x.get('possible_end_ref') for x in rt.snapshot('mother')['projects']))
            else:self.assertEqual(r['attempt'],'REPAIR' if taken else 'WAIT')
            performed=taken and mode!='material_limit'
            self.assertEqual(after['material_objects'][obj]['owner'],'other');self.assertEqual(after['sites']['home']['stock'],stock-int(performed));self.assertEqual(after['material_objects'][obj]['condition']>before,performed)
            self.assertTrue(any(p['id']=='care' for p in rt.snapshot('mother')['projects']));self.assertTrue(rt.verify()['valid']);return reserve
        finally:rt.close()
    def test_actual_relief_and_new_purpose_distinct(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);yes=self.arm(p/'yes');no=self.arm(p/'ordinary',policy=False);self.assertGreater(yes,no)
    def test_source_trial_and_uptake_contrasts(self):
        for mode in ('abstain','no_trial','no_takeup','injected_care','no_facility','forged','material_limit'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',mode)
