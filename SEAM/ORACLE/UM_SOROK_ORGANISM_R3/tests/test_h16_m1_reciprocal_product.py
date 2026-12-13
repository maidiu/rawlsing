"""H15 source-specific production and H17 independent material use meet H16 M1.
Neither the maker nor the borrower acquires the other's psyche or audit.
"""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.material_objects import resolve_productive_means_application
from um_sorok_organism.material_investments import recruit_material_investments
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment

class ReciprocalProduct(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'make','offers':[],'reencounter_offers':[],'revisions':[],'product':None,'seen_meanings':[]}
        wear=mode!='improved';dose=.05 if mode=='unchanged' else .25
        w=blank_world();w['sites']['workshop']['material_use_grants']=['teacher'];w['sites']['home']['stock']=30
        w['institutions']['workshop_steward']['artifact_loan_charter']={'id':'tool-loan','source_ref':'fiction:loan','duration_ticks':100,'lenders':['teacher'],'destinations':['workshop','home']}
        ref=stable_id('material_artifact',{'actor':'teacher','world':w['id'],'clock':1,'count':0})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fiction:productive-use','positions':[],
            'rules':[{'id':'use-rule','operation':'MAKE_OBJECT','location':'home','source_ref':'fiction:use','effective_from':0,'effective_until':None,
                'all_of':[{'kind':'BORROWED_ARTIFACT_MEANS','object_ref':ref,'minimum_condition':.65,**({'wear_per_product':dose} if wear else {})}]}]}
        actors=[adult('teacher','Teacher','workshop'),adult('mother','Mother','workshop'),adult('other','Other','workshop')]
        for a in actors:a['body']['rest']=.99
        actors[0]['projects']=[{'id':'make','object':'useful workshop things','means':['MAKE_OBJECT'],'status':'active'}]
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        def model(task,p):
            aid=p.get('actor',{}).get('id');stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                rows=p.get('practical_options',[])
                if aid=='teacher':
                    op={'make':'MAKE_OBJECT','prior':'INSPECT','offer':'OFFER_ARTIFACT_LOAN','receive':'INSPECT','future':'REPAIR','reinspect':'INSPECT'}.get(stage)
                    if op:
                        rows=[o for o in rows if o['operation']==op and o.get('project_id')==('make' if op=='MAKE_OBJECT' else None)]
                        if op!='MAKE_OBJECT':rows=[o for o in rows if o['world_request'].get('material_object_ref')==ref]
                        if op=='OFFER_ARTIFACT_LOAN':rows=[o for o in rows if o['world_request'].get('addressed_party_ref')=='mother']
                        if stage=='future':
                            rows=[o for o in rows if o.get('acquired_reciprocal_material_meanings') or o.get('acquired_own_product_reencounter_meanings')]
                            for o in rows:state['seen_meanings'].extend(o.get('acquired_reciprocal_material_meanings',[])+o.get('acquired_own_product_reencounter_meanings',[]))
                            rows=[o for o in rows if o.get('acquired_object_orientations')==['SUSTAIN']]
                        if rows:
                            self.assertEqual(len(rows),1,(stage,rows))
                            response={'task':task,'practical_option_id':rows[0]['option_id']}
                            if stage=='future' and mode in ('revise_reciprocal','revision_abstain','revision_forge','reencounter_revision'):
                                choices=rows[0].get('material_exercise_choices',[])
                                self.assertEqual(len(choices),1)
                                response['material_exercise_investment_ref']=choices[0]['investment_ref']
                            return response
                if aid=='mother' and stage=='trial':
                    rows=[x for x in p.get('possible_end_trials',[]) if x['operation']=='MAKE_OBJECT'];self.assertEqual(len(rows),1)
                    return {'task':task,'action':'MAKE_OBJECT','possible_end_trial_id':rows[0]['trial_id']}
                if aid=='mother' and stage=='project':
                    rows=[o for o in rows if o['operation']=='MAKE_OBJECT' and o.get('project_id')]
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='mother' and stage=='takeup':
                    rows=[o for o in rows if o['operation']=='INSPECT' and o['world_request'].get('material_object_ref')==state['product'] and o.get('project_id') is None]
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='mother' and stage=='notice':
                    cues=[q for q in p['experience']['perceived_cues'] if q.get('kind')=='performed_inspect' and q.get('material_object_ref')==ref]
                    if cues:return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':cues[0]['id'],'possible_object':'make a small object for my own household','possible_means':['MAKE_OBJECT'],'cue_terms':['material_object'],'origin_material_object_ref':ref}]}
                if aid=='mother' and stage=='takeup':return {'task':task,'candidates':p.get('historically_possible_source_product_takeups',[])}
                if aid=='teacher' and stage=='reinspect':
                    rows=p.get('historically_possible_open_material_revisions',[])
                    state['revisions'].extend(deepcopy(rows));self.assertEqual(len(rows),1)
                    if mode!='revision_abstain':
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':ref,
                            'material_revision_basis_ref':rows[0]['basis_ref'] if mode!='revision_forge' else 'invented',
                            'orientation':'WITHHOLD','personal_meaning':'I have done enough with this particular thing for now.'}]}
                if aid=='teacher' and stage=='receive':
                    offers=p.get('historically_possible_reciprocal_material_meanings',[]);state['offers'].extend(deepcopy(offers))
                    extra=p.get('historically_possible_own_product_reencounters',[])
                    state['reencounter_offers'].extend(deepcopy(extra))
                    if mode in ('missed_return_reencounter','reencounter_revision'):
                        self.assertFalse(offers);self.assertEqual(len(extra),1)
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':ref,
                            'own_product_reencounter_basis_ref':extra[0]['basis_ref'],'orientation':'SUSTAIN',
                            'personal_meaning':'The thing I made looks different now; I want to keep it usable without knowing what happened while away.'}]}
                    for o in offers:
                        self.assertNotIn('condition_prior',str(o));self.assertNotIn('productive_means_application',str(o));self.assertNotIn('mother',str(o))
                    if offers and mode!='abstain':
                        o=offers[0];return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':ref,
                            'reciprocal_material_basis_ref':o['basis_ref'] if mode!='forged' else 'wrong',
                            'orientation':{'withhold':'WITHHOLD','improved':'UNRESOLVED'}.get(mode,'SUSTAIN'),
                            'personal_meaning':('A changed object can matter without my deciding what to do with it.' if mode=='improved' else
                                'I want the things I make to remain usable beyond my own workshop.' if mode!='withhold' else 'I would rather leave this object alone for now.')}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model));rt=ConstitutiveRuntime(str(db),semantic=svc)
        rt.ledger.initialize(w,actors,source_seals=[('use_rule','FICTIONAL_WORLD_CONDITIONING',spec)])
        def act(a,op,status='PERFORMED',**kw):
            r=rt.step(a,requested_action=op,**kw);self.assertEqual((r['attempt'],r['status']),(op,status),r);return r
        def chosen(a,op,status='PERFORMED'):
            r=rt.step(a);self.assertEqual((r['attempt'],r['status']),(op,status),r);return r
        def world():return rt.ledger.world()[1]
        def loan(a):
            act('teacher','OFFER_ARTIFACT_LOAN',object_ref=ref,target=a);act(a,'ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher');act(a,'CARRY_ARTIFACT',object_ref=ref,target='home')
        try:
            if mode=='injected_make':act('teacher','MAKE_OBJECT')
            else:chosen('teacher','MAKE_OBJECT')
            self.assertIn(ref,world()['material_objects'])
            act('teacher','REST');act('teacher','REPAIR',object_ref=ref);act('teacher','REST')
            state['stage']='prior';chosen('teacher','INSPECT');state['stage']='offer';chosen('teacher','OFFER_ARTIFACT_LOAN')
            act('mother','ACCEPT_ARTIFACT_LOAN',object_ref=ref,target='teacher');act('mother','CARRY_ARTIFACT',object_ref=ref,target='home')
            # An actual prior repair makes the inherited trial option available.
            act('mother','REPAIR',object_ref=ref);act('mother','REST')
            # .80 prior and 1.0 after borrower repair. Two actual products
            # bring it to .50 under the high-wear rule, .90 under low wear,
            # or leave it at 1.0 with the gate-only rule.
            state['stage']='notice';act('mother','INSPECT',object_ref=ref);self.assertEqual(len(rt.snapshot('mother')['possible_ends']),1)
            state['stage']='trial';old=set(world()['material_objects']);chosen('mother','MAKE_OBJECT');product=(set(world()['material_objects'])-old).pop();state['product']=product
            apprefs=world()['material_objects'][product]['objective_labor_history'][0].get('productive_means_application_refs',[])
            if wear:self.assertEqual(resolve_productive_means_application(world(),apprefs[0])['product_ref'],product)
            state['stage']='takeup';chosen('mother','INSPECT');self.assertEqual(len(rt.snapshot('mother')['projects']),1)
            # The recipient's own product is now a source of a real acquired project.
            state['stage']='quiet';act('mother','REST')
            # One further actual production, through the newly constituted project,
            # is deliberately selected only by the later 'project' stage.
            if wear: self.assertGreater(world()['material_objects'][ref]['condition'],.65)
            state['stage']='project';old=set(world()['material_objects']);chosen('mother','MAKE_OBJECT');self.assertEqual(len(set(world()['material_objects'])-old),1)
            state['stage']='quiet';act('mother','REST');act('mother','CARRY_ARTIFACT',object_ref=ref,target='workshop')
            if mode in ('missed_return','missed_return_reencounter','reencounter_revision'):act('teacher','MOVE',object_ref='home')
            act('mother','RETURN_ARTIFACT_LOAN',object_ref=ref,target='teacher')
            if mode in ('missed_return','missed_return_reencounter','reencounter_revision'):act('teacher','MOVE',object_ref='workshop')
            act('teacher','REST');state['stage']='receive';before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'RECIPROCAL_MATERIAL_MEANING_UNQUALIFIED'):rt.step('teacher')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
            chosen('teacher','INSPECT')
            offered=mode not in ('unchanged','injected_make','missed_return','missed_return_reencounter','reencounter_revision');self.assertEqual(len(state['offers']),int(offered),state['offers'])
            formed=(offered and mode!='abstain') or mode in ('missed_return_reencounter','reencounter_revision');a=rt.ledger.actor('teacher')[1]
            self.assertEqual(len(state['reencounter_offers']),int(mode in ('missed_return','missed_return_reencounter','reencounter_revision')))
            self.assertEqual(len(a['material_investments']),int(formed))
            self.assertFalse(rt.ledger.actor('mother')[1]['material_investments'])
            if formed:
                def recruited(a,w):return recruit_material_investments(materialize(a,w),actor_access(a,w))['readset']
                self.assertTrue(recruited(a,world()))
                if 'reciprocal_material_basis' in a['material_investments'][0]:
                    # XIV: earlier true encounter is not the actual meaning-formation event.
                    bad=deepcopy(a);rec=bad['material_investments'][0];prior=rec['reciprocal_material_basis']['earlier_inspection']
                    rec['origin_event']=prior['event_ref'];rec['experience_ref']=prior['experience_ref']
                    refs=[q['id'] for q in bad['object_encounters'] if q['actor']==bad['id']
                          and q['event_ref']==rec['origin_event'] and q['experience_ref']==rec['experience_ref']
                          and q['material_object_ref']==ref]
                    self.assertIn(prior['encounter_ref'],refs);rec['source_personal_encounter_refs']=refs
                    rec['id']=stable_id('material_investment',{'actor':bad['id'],'event':rec['origin_event'],
                        'object':ref,'orientation':rec['orientation'],'source':refs[-1]})
                    from um_sorok_organism.historical_productive_reciprocity import reciprocal_basis_standing
                    self.assertTrue(reciprocal_basis_standing(bad,rec['reciprocal_material_basis']))
                    self.assertFalse(recruited(bad,world()))
                for field in ('evidence_paths','participation_history','lived_genesis_episodes','object_encounters'):
                    bad=deepcopy(a);bad[field]=[];self.assertFalse(recruited(bad,world()),field)
                bad=deepcopy(a);record=bad['material_investments'][0]
                if 'own_product_reencounter_basis' in record:
                    record['own_product_reencounter_basis']['earlier_inspection']['sign_ref']='forged'
                    self.assertNotIn('reciprocal_material_basis',record)
                else:record['reciprocal_material_basis']['received_return']['source_actor']='other'
                self.assertFalse(recruited(bad,world()))
                absent=deepcopy(world());absent['positions']['teacher']='home';self.assertFalse(recruited(a,absent))
            state['stage']='quiet';act('teacher','REST');rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            state['stage']='future';condition=world()['material_objects'][ref]['condition'];stock=world()['sites']['workshop']['stock'];sustain=formed and mode not in ('withhold','improved')
            chosen('teacher','REPAIR' if sustain else 'WAIT')
            self.assertEqual(world()['sites']['workshop']['stock'],stock-int(sustain));self.assertEqual(world()['material_objects'][ref]['condition']>condition,sustain)
            self.assertEqual(bool(state['seen_meanings']),formed)
            if mode in ('revise_reciprocal','revision_abstain','revision_forge','reencounter_revision'):
                from um_sorok_organism.material_investments import material_investment_standing
                state['stage']='quiet';act('teacher','REST')
                state['stage']='reinspect';before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                if mode=='revision_forge':
                    with self.assertRaisesRegex(InvalidDevelopment,'OPEN_MATERIAL_REVISION_UNQUALIFIED'):rt.step('teacher')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']));return
                chosen('teacher','INSPECT');self.assertEqual(len(state['revisions']),1)
                revised=rt.ledger.actor('teacher')[1];records=revised['material_investments'];old=records[0]
                self.assertEqual(old,a['material_investments'][0])
                self.assertEqual(len(records),2 if mode in ('revise_reciprocal','reencounter_revision') else 1)
                self.assertTrue(material_investment_standing(revised,old))
                if mode in ('revise_reciprocal','reencounter_revision'):
                    new=records[-1];self.assertEqual(new['material_revision_basis']['prior_investment_ref'],old['id'])
                    self.assertTrue(material_investment_standing(revised,new))
                    self.assertEqual(recruited(revised,world()),[new['id']])
                    cut=deepcopy(revised)
                    for path in cut['evidence_paths']:path.pop('selected_open_material_exercise_analytic_only',None)
                    self.assertTrue(material_investment_standing(cut,old));self.assertFalse(material_investment_standing(cut,new))
                    self.assertEqual(recruited(cut,world()),[old['id']])
                else:self.assertEqual(recruited(revised,world()),[old['id']])
                snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
                self.assertEqual(snap,(rt.ledger.world(),rt.ledger.actors()))
                self.assertEqual(recruited(rt.ledger.actor('teacher')[1],world()),[records[-1]['id']])
            state['stage']='quiet';act('teacher','REST');loan('other');stock=world()['sites']['home']['stock'];act('other','MAKE_OBJECT','PERFORMED' if sustain or mode in ('unchanged','improved') else 'BLOCKED')
            self.assertEqual(world()['sites']['home']['stock'],stock-2*int(sustain or mode in ('unchanged','improved')));self.assertEqual(world()['material_objects'][ref]['owner'],'workshop_steward');self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_reciprocal_product_course(self):
        for mode in ('sustain','withhold','abstain','unchanged','improved','injected_make','missed_return','missed_return_reencounter','forged','revise_reciprocal','revision_abstain','revision_forge','reencounter_revision'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
