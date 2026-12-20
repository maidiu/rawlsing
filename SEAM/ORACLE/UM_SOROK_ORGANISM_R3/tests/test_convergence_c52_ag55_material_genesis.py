"""AG55 detached H48 × H62 witness adapted to the actual joined tree.
Controlled semantic selection and authored material premises, not autonomous/live proof.
Archive SHA256: 42abbd776271107d9a72fa358b65390da99b92a66bde9b67a17032a8330cc68f.
"""
from pathlib import Path
import tempfile, unittest
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY, history
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.organism import eligible
from um_sorok_organism.material_provisioning import RECOVERY_PRODUCTION_POLICY
from test_h42_m2_dependent_care import fixture, do


class MaterialGenesis(unittest.TestCase):
    def arm(self, mode):
        ctl={'phase':'support','op':'MEAL','end':None,'project':None}
        supported=mode in ('child','child_nonformation')
        used=mode not in ('abstain','no_input')
        def model(task,p):
            aid=p.get('actor',{}).get('id'); phase=ctl['phase']
            if task=='expression':
                return {'task':task,'surface':'Ordinary activity.'}
            if task=='actor_attempt':
                if aid=='mother' and phase=='support':
                    q=[v for v in p.get('practical_options',[]) if v.get('grounds_status')=='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT']
                    addresses={v['world_request']['addressed_party_ref'] for v in q}
                    self.assertEqual(addresses,set() if mode=='no_input' else {None,'nadia'})
                    z=[v for v in q if v['world_request']['addressed_party_ref']==('nadia' if supported else None)]
                    if used:
                        self.assertEqual(len(z),1)
                        return {'task':task,'practical_option_id':z[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if aid!='nadia':
                    if aid=='mother' and phase=='later_care':
                        q=[v for v in p.get('practical_options',[]) if v.get('operation')=='CARE' and v.get('project_id')=='care' and v['world_request']['addressed_party_ref']=='nadia']
                        return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'REST'}
                    return {'task':task,'action':'WAIT'}
                if ctl['op']=='TRIAL':
                    q=[v for v in p.get('possible_end_trials',[]) if v.get('operation')=='EAT' and v.get('possible_end_ref')==ctl['end']]
                    self.assertEqual(len(q),1)
                    return {'task':task,'possible_end_trial_id':q[0]['trial_id']}
                q=[v for v in p.get('practical_options',[]) if v.get('operation')=='EAT' and v.get('project_id')==(ctl['project'] if ctl['op']=='PROJECT' else None) and v.get('world_request',{}).get('addressed_party_ref') is None and v.get('world_request',{}).get('material_object_ref') is None and not v.get('selected_self_meal_source')]
                return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
            if task=='development':
                c=[]; ex=p['experience']
                if aid=='nadia' and phase=='notice':
                    signs=[v for v in ex.get('perceived_cues',[]) if v.get('kind')=='performed_eat' and v.get('source_actor')==aid]
                    if signs:
                        c=[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':signs[0]['id'],'possible_object':'Obtain nourishment through my own eating','possible_means':['EAT'],'cue_terms':['own_food_available']}]
                elif aid=='nadia' and phase=='takeup' and mode!='child_nonformation':
                    if ex.get("own_action")=="EAT" and ex.get("status")=="PERFORMED":
                        ends=[e for e in p["actor_possible_ends"] if e["id"]==ctl["end"] and e["status"]=="POSSIBLE_NOT_ACQUIRED_MOTIVE"]
                        self.assertEqual(len(ends),1)
                        e=ends[0];trials=[t for t in e.get("trial_history",[]) if t["operation"]=="EAT" and t["actor_experienced_status"]=="PERFORMED"]
                        self.assertEqual(len(trials),1)
                        self.assertNotEqual(trials[0]["experience_ref"],ex["ref"])
                        sel=ex.get("own_practical_selection") or {}
                        self.assertEqual(sel.get("selected_project_refs"),[])
                        self.assertIsNone(sel.get("possible_end_trial"))
                        signs=[z for z in ex.get("perceived_cues",[]) if z["kind"]=="performed_eat" and z.get("source_actor")==aid]
                        self.assertEqual(len(signs),1)
                        c=[{"kind":"TAKE_UP_POSSIBLE_END","possible_end_ref":e["id"],"means":["EAT"],"priority":.32,"later_perceived_cue_ref":signs[0]["id"]}]
                elif aid=='nadia' and phase=='routine':
                    c=[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':v['basis'],'window_days':20,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for v in p.get('historically_possible_recurrent_routines',[]) if v['basis']['operation']=='EAT']
                return {'task':task,'candidates':c}
            raise RuntimeError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life'); r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,people=fixture(); s=w['sites']['workshop']; s.pop('food_production')
                s['stock']=0. if mode=='no_input' else 1.; s['recovery_stock']=0.
                s['recovery_production']={'id':'support-work','source_ref':'authored-material-conversion','controller':'workshop_steward','policy':RECOVERY_PRODUCTION_POLICY,'effective_from':0,'units_per_work_beat':1.,'units_per_work_hour':1.}
                s['bodily_support']={'id':'warm-recovery','source_ref':'authored-material-support','policy':REPLENISH_POLICY,'controller':'workshop_steward','opening_stock':0.,'unit_price':.25,'illness_relief_per_use':0.,'replenishment':{'rest':.4,'comfort':.4},'dependent_support':True,'publicly_present':True}
                w['accounts']['mother']=1.; w['accounts']['neighbor']=1.; w['holdings']['nadia']={'food':16}
                next(x for x in people if x['id']=='nadia')['body'].update(rest=.03,comfort=.1,nutrition=.3)
                for x in people: x['projects']=[]
                m=next(x for x in people if x['id']=='mother'); m['body']['rest']=.22
                m['projects']=[{'id':'care','object':'care for Nadia','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
                r.ledger.initialize(w,people)
                def child(): return r.ledger.actor('nadia')[1]
                def world(): return r.ledger.world()[1]
                food=w['sites']['workshop']['food']
                self.assertEqual(do(r,'father','WORK')['status'],'PERFORMED')
                produced=world()['material_claims'][-1]['recovery_production']
                self.assertEqual(produced['recovery_output_units'],int(mode!='no_input'))
                self.assertEqual(produced['stock_input_consumed'],int(mode!='no_input'))
                self.assertEqual(world()['sites']['workshop']['food'],food)
                self.assertEqual(world()['accounts']['father'],.25)
                self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                self.assertFalse(eligible(child()['body'],'EAT')[0])
                self.assertFalse(eligible(r.ledger.actor('mother')[1]['body'],'CARE')[0])
                before=child()['body']['rest']; before_m=r.ledger.actor('mother')[1]['body']['rest']
                x=r.step('mother')
                self.assertEqual((x['attempt'],x['status']),('USE_BODILY_SUPPORT' if used else 'WAIT','PERFORMED'))
                self.assertEqual(world()['sites']['workshop']['recovery_stock'],int(mode=='abstain'))
                self.assertFalse(any(e['actor']=='nadia' and e['action']=='USE_BODILY_SUPPORT' for e in world()['public_history']))
                self.assertEqual(child()['body']['rest']>before,supported)
                self.assertEqual(r.ledger.actor('mother')[1]['body']['rest']>before_m,mode=='self')
                ctl.update(phase='notice',op='MEAL'); x=r.step('nadia')
                self.assertEqual((x['attempt'],x['status']),('EAT' if supported else 'WAIT','PERFORMED'))
                if supported:
                    self.assertEqual(len(child()['possible_ends']),1)
                    self.assertEqual(world()['holdings']['nadia']['food'],15)
                    ctl.update(phase='',op='TRIAL',end=child()['possible_ends'][0]['id'])
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    ctl.update(phase='takeup',op='MEAL')
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    ps=child()['projects']; self.assertEqual(len(ps),int(mode=='child'))
                    if ps:
                        ctl.update(phase='routine',op='PROJECT',project=ps[0]['id'])
                        for _ in range(3): self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                        rows=[p for p in acquired_routine_processes(world()) if p['kind']=='QUALIFIED_SELF_MEAL']
                        self.assertEqual(len(rows),1)
                        r.background(4,[{**rows[0],'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}])
                        self.assertEqual(world()['holdings']['nadia']['food'],6)
                else:
                    self.assertFalse(child()['possible_ends'])
                ctl['phase']='later_care'; x=r.step('mother')
                self.assertEqual((x['attempt'],x['status']),('CARE' if mode=='self' else 'REST','PERFORMED'))
                self.assertEqual(len(child()['projects']),int(mode=='child'))
                self.assertEqual(len(world().get('bodily_material_history',[])),int(used))
                history(world()); snap=(r.ledger.world(),r.ledger.actors())
                self.assertTrue(r.verify()['valid']); r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally: r.close()

    def test_five_distinct_material_histories(self):
        for mode in ('self','child','child_nonformation','abstain','no_input'):
            with self.subTest(mode=mode): self.arm(mode)

if __name__=='__main__': unittest.main()
