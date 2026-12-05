"""Actual lending can enable a new personally taken-up productive course."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,stable_id,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,temporal_material_gate_boundaries

class BorrowedMeans(unittest.TestCase):
    def setup(self,db,*,notice=True,successor=False,bound=False):
        control={'stage':'quiet','notice':notice,'offers':[],'end':None}
        w=blank_world();w['sites']['workshop']['material_use_grants']=['teacher']
        charter={'id':'tool-loan','source_ref':'fiction:tool-loan','duration_ticks':20,
                 'lenders':['teacher'],'destinations':['workshop','home']}
        inst=w['institutions']['workshop_steward'];inst['artifact_loan_charter']=charter
        if successor:inst['artifact_loan_charter_successions']=[{'effective_from':12,'source_ref':'fiction:withdraw-tool-loans','prior_charter_digest':digest(charter),'charter':None}]
        ref=stable_id('material_artifact',{'actor':'teacher','world':w['id'],'clock':1,'count':0})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:borrowed-tool-use','positions':[],
              'rules':[{'id':'tool-'+op,'operation':op,'location':'home','source_ref':'fiction:tool-'+op,
                        'effective_from':0,'effective_until':None,'all_of':[{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':ref,'minimum_condition':.3}]} for op in ('PRACTICE','MAKE_OBJECT')]}
        actors=[adult('teacher','Teacher','workshop'),adult('mother','Mother','workshop'),adult('other','Other')]
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                if p['actor']['id']=='mother' and control['stage']=='trial':
                    rows=[x for x in p.get('possible_end_trials',[]) if x['operation']=='MAKE_OBJECT'];control['offers'].extend(rows)
                    if rows:return {'task':task,'action':'MAKE_OBJECT','possible_end_trial_id':rows[0]['trial_id']}
                if p['actor']['id']=='mother' and bound and control['stage']=='takeup':
                    rows=[o for o in p.get('practical_options',[]) if o['operation']=='INSPECT'
                          and o['world_request']['material_object_ref']==control.get('product')
                          and o['grounds_status']=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if p['actor']['id']=='mother' and control['stage']=='project':
                    rows=[x for x in p.get('practical_options',[]) if x['operation']=='MAKE_OBJECT' and x.get('project_id')]
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='mother' and control['stage']=='notice' and control['notice']:
                    cues=[q for q in p['experience']['perceived_cues'] if q.get('material_object_ref')==ref]
                    if cues:return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':cues[0]['id'],'possible_object':'make useful things at home','possible_means':['MAKE_OBJECT'],'cue_terms':['material_object'],**({'origin_material_object_ref':ref} if bound else {})}]}
                if p['actor']['id']=='mother' and control['stage']=='takeup' and control['end']:
                    if bound:
                        rows=p.get('historically_possible_source_product_takeups',[]);self.assertEqual(len(rows),1)
                        return {'task':task,'candidates':rows}
                    return {'task':task,'candidates':[{'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':control['end'],'means':['MAKE_OBJECT']}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(str(db),semantic=service)
        rt.ledger.initialize(w,actors,source_seals=[('tool_charter','FICTIONAL_WORLD_CONDITIONING',{'charter':charter,'successors':inst.get('artifact_loan_charter_successions'),'rules':spec})])
        self.assertEqual(rt.step('teacher',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
        self.assertIn(ref,rt.ledger.world()[1]['material_objects'])
        return rt,control,ref,service

    def loan(self,rt,ref):
        from um_sorok_organism.material_objects import qualified_borrowed_means
        def available():return qualified_borrowed_means(rt.ledger.world()[1],'mother','workshop',ref)[0]
        self.assertEqual(available(),'NOT_MET')
        self.assertEqual(rt.step('teacher',requested_action='OFFER_ARTIFACT_LOAN',object_ref=ref,target='mother')['status'],'PERFORMED')
        self.assertEqual(available(),'NOT_MET')
        self.assertEqual(rt.step('mother',requested_action='ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher')['status'],'PERFORMED')
        self.assertEqual(available(),'MET')
        self.assertEqual(rt.step('mother',requested_action='CARRY_ARTIFACT',object_ref=ref,target='home')['status'],'PERFORMED')
        self.assertEqual(available(),'NOT_MET')

    def test_actual_new_end_trial_and_optional_takeup(self):
        for notice in (True,False):
            with self.subTest(notice=notice),tempfile.TemporaryDirectory() as d:
                rt,c,ref,svc=self.setup(Path(d)/'world',notice=notice)
                try:
                    self.loan(rt,ref)
                    self.assertEqual(rt.ledger.actor('mother')[1]['projects'],[])
                    self.assertEqual(rt.step('other',requested_action='MAKE_OBJECT')['status'],'BLOCKED')
                    # Actual prior material repair recruits the incumbent making
                    # possibility; possession alone cannot offer the new trial.
                    self.assertEqual(rt.step('mother',requested_action='REPAIR',object_ref=ref)['status'],'PERFORMED')
                    rt.step('mother',requested_action='REST')
                    c['stage']='notice';self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=ref)['status'],'PERFORMED')
                    ends=rt.ledger.actor('mother')[1]['possible_ends'];self.assertEqual(len(ends),int(notice));self.assertEqual(rt.ledger.actor('mother')[1]['projects'],[])
                    if notice:c['end']=ends[0]['id']
                    c['stage']='trial';before=rt.ledger.world()[1]['sites']['home']['stock'];r=rt.step('mother')
                    self.assertEqual(r['attempt'],'MAKE_OBJECT' if notice else 'WAIT');self.assertEqual(r['status'],'PERFORMED')
                    self.assertEqual(rt.ledger.world()[1]['sites']['home']['stock'],before-2*int(notice))
                    self.assertEqual(rt.ledger.actor('mother')[1]['projects'],[])
                    c['stage']='takeup';rt.step('mother',requested_action='INSPECT',object_ref=ref)
                    self.assertEqual(len(rt.ledger.actor('mother')[1]['projects']),int(notice))
                    c['stage']='quiet';rt.step('mother',requested_action='REST')
                    c['stage']='project';r=rt.step('mother');self.assertEqual(r['attempt'],'MAKE_OBJECT' if notice else 'WAIT');self.assertEqual(r['status'],'PERFORMED')
                    w=rt.ledger.world()[1];self.assertEqual(w['sites']['home']['stock'],before-4*int(notice));self.assertEqual(w['material_objects'][ref]['owner'],'workshop_steward')
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_expiry_and_charter_withdrawal_split_actual_practice(self):
        for successor in (False,True):
            with self.subTest(successor=successor),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'world';rt,c,ref,svc=self.setup(db,successor=successor)
                try:
                    self.loan(rt,ref);w=rt.ledger.world()[1];start=w['clock'];deadline=12 if successor else 23
                    self.assertEqual(evaluate_material_conjunction(w,'mother','home','PRACTICE')['decision'],'PERMITTED_BY_ALL_RULES')
                    self.assertEqual(evaluate_material_conjunction(w,'other','home','PRACTICE')['decision'],'BLOCKED')
                    bounds=temporal_material_gate_boundaries(w,'mother','home','PRACTICE',start,deadline)
                    self.assertEqual(bounds[0]['at'],deadline)
                    source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'mother','location':'home','start_clock':start,'end_clock':deadline+3,'max_hours_per_active_day':1.,'description':'Explicit bounded practice course'})['source_ref']
                    process={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'mother','location':'home','source_ref':source,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                    old=(rt.ledger.world(),rt.ledger.actors())
                    with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):rt.background(deadline-start+1,[process])
                    self.assertEqual((rt.ledger.world(),rt.ledger.actors()),old)
                    self.assertTrue(rt.background(deadline-start,[process])['period']['supported_practice_doses'])
                    self.assertFalse(rt.background(1,[process])['period']['supported_practice_doses'])
                    self.assertEqual(rt.ledger.world()[1]['material_objects'][ref]['possessor'],'mother')
                    self.assertEqual(rt.step('mother',requested_action='MAKE_OBJECT')['status'],'BLOCKED')
                    snap=(rt.ledger.world(),rt.ledger.actors());self.assertTrue(rt.verify()['valid'])
                finally:rt.close()
                rt=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
                    self.assertEqual(rt.step('mother',requested_action='CARRY_ARTIFACT',object_ref=ref,target='workshop')['status'],'PERFORMED')
                    self.assertEqual(rt.step('mother',requested_action='RETURN_ARTIFACT_LOAN',object_ref=ref,target='teacher')['status'],'PERFORMED');self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_same_possible_end_later_independent_expiry(self):
        with tempfile.TemporaryDirectory() as d:
            rt,c,ref,svc=self.setup(Path(d)/'world')
            try:
                self.loan(rt,ref)
                self.assertEqual(rt.step('mother',requested_action='REPAIR',object_ref=ref)['status'],'PERFORMED')
                rt.step('mother',requested_action='REST');c['stage']='notice'
                self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=ref)['status'],'PERFORMED')
                end=deepcopy(rt.ledger.actor('mother')[1]['possible_ends'][0]);self.assertEqual(end['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE')
                c['stage']='quiet';now=rt.ledger.world()[1]['clock'];rt.background(23-now,[])
                self.assertEqual(rt.ledger.actor('mother')[1]['possible_ends'][0],end)
                before=rt.ledger.world()[1]['sites']['home']['stock'];c['stage']='trial'
                r=rt.step('mother');self.assertEqual((r['attempt'],r['status']),('MAKE_OBJECT','BLOCKED'))
                self.assertEqual(rt.ledger.world()[1]['sites']['home']['stock'],before)
                actor=rt.ledger.actor('mother')[1];self.assertEqual(actor['projects'],[])
                self.assertEqual(actor['possible_ends'][0]['status'],'POSSIBLE_NOT_ACQUIRED_MOTIVE')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_particular_source_making_trial_shared_binder_adverse(self):
        # H15 M1 receiving amendment: original adverse preserved at exact M2
        # HEAD and red-reproduction log; now require the corrected behavior.
        for expired in (False,True):
            with self.subTest(expired=expired),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'world';rt,c,ref,svc=self.setup(db,bound=True)
                try:
                    self.loan(rt,ref);self.assertEqual(rt.step('mother',requested_action='REPAIR',object_ref=ref)['status'],'PERFORMED')
                    rt.step('mother',requested_action='REST');c['stage']='notice'
                    self.assertEqual(rt.step('mother',requested_action='INSPECT',object_ref=ref)['status'],'PERFORMED')
                    e=rt.ledger.actor('mother')[1]['possible_ends'][0];c['end']=e['id']
                    if expired:rt.background(23-rt.ledger.world()[1]['clock'],[])
                    before=rt.ledger.world()[1];c['stage']='trial';r=rt.step('mother')
                    self.assertEqual((r['attempt'],r['status']),('MAKE_OBJECT','BLOCKED' if expired else 'PERFORMED'))
                    after=rt.ledger.world()[1];trial=rt.ledger.actor('mother')[1]['possible_ends'][0]['trial_history'][0]
                    self.assertEqual(trial['source_material_object_ref'],ref)
                    self.assertEqual(after['sites']['home']['stock'],before['sites']['home']['stock']-(0 if expired else 2))
                    self.assertEqual(after['material_objects'][ref]['owner'],before['material_objects'][ref]['owner'])
                    produced=set(after['material_objects'])-set(before['material_objects'])
                    self.assertEqual(len(produced),0 if expired else 1)
                    if not expired:
                        c['stage']='takeup';c['product']=produced.pop();self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                        self.assertEqual(len(rt.ledger.actor('mother')[1]['projects']),1)
                        project=rt.ledger.actor('mother')[1]['projects'][0];basis=project['source_product_takeup_basis']
                        self.assertEqual((basis['source_object_ref'],basis['product_ref']),(ref,c['product']))
                        self.assertEqual(trial['personally_received_produced_object_ref'],c['product'])
                        from um_sorok_organism.historical_productive_source import product_project_available
                        a=rt.ledger.actor('mother')[1];self.assertTrue(product_project_available(a,project,'home'))
                        a['object_encounters']=[x for x in a['object_encounters'] if x['event_ref']!=e['origin_event']]
                        self.assertFalse(product_project_available(a,project,'home'))
                        c['stage']='quiet';rt.step('mother',requested_action='REST');rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                        c['stage']='project';self.assertEqual(rt.step('mother')['status'],'PERFORMED')
                        self.assertEqual(rt.ledger.world()[1]['sites']['home']['stock'],before['sites']['home']['stock']-4)
                    else:self.assertEqual(rt.ledger.actor('mother')[1]['projects'],[])
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_severed_source_does_not_confer_permission(self):
        with tempfile.TemporaryDirectory() as d:
            rt,c,ref,svc=self.setup(Path(d)/'world')
            try:
                self.loan(rt,ref);w=rt.ledger.world()[1]
                for key in ('public_history','material_claims'):
                    bad=deepcopy(w);bad[key]=[r for r in bad[key] if r.get('action')!='ACCEPT_ARTIFACT_LOAN' and r.get('custody',{}).get('kind')!='ACCEPT_ARTIFACT_LOAN'];before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'ARTIFACT_LOAN_NO_EXACT_OCCURRENCE'):evaluate_material_conjunction(bad,'mother','home','MAKE_OBJECT')
                    self.assertEqual(bad,before)
            finally:rt.close()
if __name__=='__main__':unittest.main()
