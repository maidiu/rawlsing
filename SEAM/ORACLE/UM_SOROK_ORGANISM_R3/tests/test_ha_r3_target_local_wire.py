"""Actual vocal concern -> distinct work -> optional new livelihood undertaking."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from unittest.mock import patch
from um_sorok_organism import runtime as runtime_module
from um_sorok_organism.inference_lab import WorkloadCapture
from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
from um_sorok_organism.types import digest
from um_sorok_organism.historical_vocal_livelihood import require_vocal_livelihood_ancestry
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import blank_world,newborn,adult
from um_sorok_organism.constitution import materialize,compose,actor_access
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment

def e_is_wait(p):return p['experience'].get('own_action')=='WAIT'

class TargetLocalWire(unittest.TestCase):
    def test_native_profiled_and_exact_replay(self):
        from test_inference_handoffs_r1 import SONNET,DEEP
        from um_sorok_organism.inference_lab import ExactTapeProvider
        with TemporaryDirectory() as d:
            baseline,_,_=self.arm(str(Path(d)/'native'),'inhabited')
            for i,profile in enumerate((SONNET,DEEP)):
                state,doc,wit=self.arm(str(Path(d)/('mock'+str(i))),'inhabited',profile=profile)
                self.assertEqual(state,baseline)
                self.assertEqual(len(verify_admissions(doc,wit)),2)
                tape=ExactTapeProvider(doc,source_head='89f3502bc8a83e6b966209571c969598b0885586',original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
                replay,_,_=self.arm(str(Path(d)/('replay'+str(i))),'inhabited',tape=tape)
                tape.finish();self.assertEqual(replay,baseline)
                print('NATIVE_MOCK_TAPE equality profile',i,flush=True)

    def arm(self,db,mode,forged=False,profile=None,tape=None):
        ctl={'phase':'signal','other':None,'project':None};offers=[]
        capture=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HA_R3_C90_ANCESTOR',sourcefree_fixture_attested=True)
        observer=AdmissionCapture(capture);native=runtime_module.admit;pending=[False]
        wirecap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HA_R3_C90_TARGET_LOCAL',sourcefree_fixture_attested=True)
        wireobserver=AdmissionCapture(wirecap);wire_pending=[False]
        def observe(*args,**kw):
            if wire_pending[0]:wire_pending[0]=False;return wireobserver.invoke(native,*args,**kw)
            if pending[0]:pending[0]=False;return observer.invoke(native,*args,**kw)
            return native(*args,**kw)
        def policy(task,p):
            aid=p.get('actor',{}).get('id');ph=ctl['phase']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid!='nadia':
                    if aid=='father' and ph=='purchase-witness':
                        row,=[q for q in p['practical_options'] if q.get('project_id')=='purchase:father' and q.get('operation')=='BUY_FOOD']
                        return {'task':task,'practical_option_id':row['option_id']}
                    return {'task':task,'action':'SPEAK' if p.get('requesting_actor') else 'REST'}
                if ph=='signal':
                    if not ctl['other']:return {'task':task,'action':'SIGNAL'}
                    row,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']==ctl['other']]
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='trial':
                    row,=[q for q in p['possible_end_trials'] if q.get('historical_ordinary_vocal_basis_ref')]
                    return {'task':task,'possible_end_trial_id':row['trial_id']}
                if ph=='buy':
                    row,=[q for q in p['practical_options'] if q.get('project_id')=='buy-seed' and q.get('operation')=='BUY_FOOD']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='meal':return {'task':task,'action':'EAT'}
                if ph in ('renewed','value-origin','value-home'):
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='renewed-song' and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if ph in ('exercise','return'):
                    row,=[q for q in p['practical_options'] if q.get('operation')=='SING' and q.get('project_id')==ctl['project'] and q.get('grounds_status')!='CURRENT_PLURAL_VOCAL_INVITATION']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='work':
                    row,=[q for q in p['practical_options'] if q.get('project_id')=='work-seed' and q.get('operation')=='WORK']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph in ('later','value-workshop'):
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='livelihood' and q.get('operation')=='WORK']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                return {'task':task,'action':'SING' if ph in ('own','takeup') else 'WAIT'}
            self.assertEqual(task,'development');cs=[]
            if aid=='nadia':
                cs=p.get('historically_possible_social_vocal_development',[])
                if ph=='own':cs=cs+[q for q in p.get('historically_possible_genetic_ends',[]) if q.get('productive_vocal_basis',{}).get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE']
                if ph=='takeup':cs=cs+p.get('historically_possible_productive_vocal_takeups',[])
                if ph=='witness' and any(c.get('kind')=='performed_work' and c.get('source_actor')=='father' for c in p['experience']['perceived_cues']):
                    cs=cs+[{'kind':'ADD_PROJECT','project':{'id':'work-seed','object':'Try the available material work','means':['WORK'],'priority':.3}}]
                if ph=='purchase-witness' and any(c.get('kind')=='performed_buy_food' and c.get('source_actor')=='father' for c in p['experience']['perceived_cues']):
                    cs=cs+[{'kind':'ADD_PROJECT','project':{'id':'buy-seed','object':'Try buying food as seen','means':['BUY_FOOD'],'priority':.3}}]
                if ph=='return':
                    rows=p.get('historically_exercised_formation_sources',[])
                    found=[q for q in rows if q['source_form_ref']=='income_for_music']
                    self.assertEqual(len(found),1,rows)
                    q=found[0];self.assertEqual(q['exercised_operation'],'WORK')
                    self.assertEqual(q['source_location'],'workshop')
                    if mode in ('inhabited','return-decline'):
                        e=p['experience'];sign=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_sing' and c.get('source_actor')=='nadia')
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'material_life_and_song','kind':'MEDIATOR','content':'Earlier work is part of my life, and I can now sing for another purpose','cues':['sing'],'enables':['SING'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['income_for_music'],'exercised_form_source_refs':['income_for_music']},'new_undertaking':{'id':'renewed-song','object':'Explore singing apart from work','motive':'Continue a cultural activity','means':['SING'],'priority':.8}}]
                if ph=='value-origin':
                    e=p['experience'];forms=p['actor_forms'];sources=['income_for_music','material_life_and_song']
                    prior=[]
                    for fid in sources:
                        form=forms[fid];event=form['historical_formation']['event']
                        from um_sorok_organism.types import stable_id
                        ex=form['historical_formation']['experience_ref']
                        prior.append(stable_id('personally_lived_genesis_episode',{'actor':'nadia','event':event,'experience':ex}))
                    sign=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_sing' and c.get('source_actor')=='nadia')
                    if True:
                        cs.append({'kind':'ADD_FORM','form':{'id':'reconsider_two','kind':'MEDIATOR','content':'I need not pursue either acquired undertaking in the same way today','cues':['sing','work'],'enables':[],'scope':{'locations':['home','workshop']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':prior,'source_form_refs':sources},'source_links':[{'source_form_ref':fid,'direction':'FROM_NEW_FORM','relation':'INHIBITS','contexts':[('home' if fid=='income_for_music' else 'workshop') if forged else ('workshop' if fid=='income_for_music' else 'home')]} for fid in sources]})
                if ph=='value-home' and e_is_wait(p):
                    rows=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[]) if q['basis']['source_form_ref']=='reconsider_two' and q['basis']['target_form_ref']=='material_life_and_song']
                    self.assertEqual(len(rows),1,rows)
                    if mode=='inhabited':
                        b=rows[0];cs.append({'kind':'REVALUE_RELATION','relation_id':b['basis']['relation_ref'],'new_relation':'SUPPORTS','reconstitution_basis_ref':b['basis_ref']})
                if ph in ('value-home','value-workshop'):
                    
                    if ph=='value-workshop' or (ph=='value-home' and e_is_wait(p)):
                        print('REVISION_CONTEXT',mode,ph,[(q.get('kind'),q.get('relation_ref'),q.get('source_directly_recruited'),q.get('source_form_ref'),q.get('target_form_ref')) for q in p['selected_constitution']['currents'] if q.get('source_form_ref')=='reconsider_two'],[q.get('basis',{}).get('relation_ref') for q in p.get('historically_possible_reconstitutive_relation_revisions',[])],flush=True)
                if ph=='work':
                    rows=p.get('historically_possible_vocal_livelihood_sources',[]);offers.extend(deepcopy(rows))
                    if rows and mode!='decline':
                        b,=rows;e=p['experience'];ref=b['work']['sign_ref']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'income_for_music','kind':'MEDIATOR','content':'Working to sustain a life in which music still matters','cues':['work'],'enables':['WORK'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[ref],'prior_episode_refs':[b['vocal']['episode_ref']],'source_form_refs':[],'vocal_livelihood_source_ref':b['id'] if mode!='forge' else 'invented',**({'vocal_livelihood_recruitment_mode':'INHABITED_LOCAL_CONTEXT'} if mode in ('inhabited','return-decline') else {})},'new_undertaking':{'id':'livelihood','object':'Sustain time for music','motive':'A material way to maintain the possibility of music','means':['WORK'],'priority':.7}}]
            return {'task':task,'candidates':cs}
        def dispatch(task,p):
            if task=='development' and p['actor']['id']=='nadia' and ctl['phase'] in ('value-origin','value-home'):
                expected=policy(task,p)
                if not any(c.get('kind')=='REVALUE_RELATION' or (c.get('kind')=='ADD_FORM' and c.get('form',{}).get('id')=='reconsider_two') for c in expected['candidates']):return expected
                if tape is not None:
                    result=tape.propose(task,p);self.assertEqual(result,expected);return result
                if profile is None:return expected
                from dataclasses import replace
                from um_sorok_organism.inference_handoffs import expand_development_decisions,development_offer_contract
                from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
                from test_inference_handoffs_r1 import opts,body,reply
                decisions=[]
                for c in expected['candidates']:
                    if c.get('kind')=='REVALUE_RELATION':
                        field='historically_possible_reconstitutive_relation_revisions'
                        idx=next(i for i,q in enumerate(p[field]) if q['basis_ref']==c['reconstitution_basis_ref'])
                        self.assertIn('RECONSTITUTIVE_RELATION_REVISION',development_offer_contract(p)[field])
                        decisions.append({'offer':field,'index':idx,'construct':'RECONSTITUTIVE_RELATION_REVISION','augment':{'new_relation':c['new_relation']}})
                    else:decisions.append({'candidate':c})
                decision={'task':'development','decisions':decisions}
                self.assertEqual(expand_development_decisions(p,decision),expected)
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{'task':task,'actor_source_packet':p})
                    return reply(profile,decision)
                provider=ExplicitJSONLLMProvider(**opts(replace(profile,development_scaffold=True)),transport=transport,compact_exact_packet=True,compact_structured_packet=True)
                actual=wirecap.invoke(provider,task,p);self.assertEqual(actual,expected);wire_pending[0]=True;return actual
            if mode in ('form','inhabited','return-decline') and task=='development' and ((p.get('historically_possible_vocal_livelihood_sources') and ctl['phase']=='work') or (p.get('historically_possible_vocal_reproduction_sources') and ctl['phase']=='return')):
                out=capture.invoke(CallbackLLMProvider(policy),task,p);pending[0]=True;return out
            return policy(task,p)
        def runtime():return ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(dispatch)))
        rt=runtime()
        def actor():return rt.ledger.actor('nadia')[1]
        def world():return rt.ledger.world()[1]
        try:
            parents=[adult('father','Father'),adult('mother','Mother')]
            for a in parents:a['projects']=[{'id':'speech:'+a['id'],'object':'ordinary vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            parents[0]['projects'].append({'id':'purchase:father','object':'Buy food','means':['BUY_FOOD'],'priority':.3,'status':'active'})
            w=blank_world();w['sites']['workshop']['food']=2;w['accounts']['father']=1.;rt.ledger.initialize(w,[newborn('nadia','Nadia'),*parents]);rt.step('nadia')
            ref=next(q['id'] for q in actor()['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'))
            start=world()['clock'];src=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':start,'end_clock':start+180,'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref']
            rt.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':src,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
            ctl['other']='father';self.assertEqual(rt.step('nadia')['coactor'],'SPEAK');rt.background(14);ctl['other']='mother';self.assertEqual(rt.step('nadia')['coactor'],'SPEAK');rt.step('mother')
            ctl['phase']='own';self.assertEqual(rt.step('nadia')['attempt'],'SING');rt.background(2)
            ctl['phase']='trial';self.assertEqual(rt.step('nadia')['attempt'],'SING');ctl['phase']='takeup';self.assertEqual(rt.step('nadia')['status'],'PERFORMED');proj,=actor()['projects'];ctl.update(phase='exercise',project=proj['id']);self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            # A long elapsed period is explicitly compressed, not fabricated daily scenes.
            ctl['phase']='plain';rt.background(3000);rt.background(3650)
            self.assertGreaterEqual(actor()['age_days'],18*365)
            for _ in range(4):rt.step('nadia',requested_action='REST')
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            rt.step('father',requested_action='MOVE',object_ref='workshop')
            for _ in range(4):rt.step('father',requested_action='REST')
            ctl['phase']='witness';rt.step('father',requested_action='WORK');self.assertIn('work-seed',[p['id'] for p in actor()['projects']])
            ctl['phase']='purchase-witness';self.assertEqual(rt.step('father')['attempt'],'BUY_FOOD');self.assertIn('buy-seed',[p['id'] for p in actor()['projects']])
            ctl['phase']='work';before=(deepcopy(world()),deepcopy(actor()))
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_VOCAL_LIVELIHOOD_SOURCE'):rt.step('nadia')
                self.assertEqual((world(),actor()),before);return
            with patch.object(runtime_module,'admit',side_effect=observe):res=rt.step('nadia')
            self.assertEqual((res['attempt'],res['status']),('WORK','PERFORMED'));self.assertEqual(len(offers),1)
            self.assertEqual(world()['accounts']['nadia'],.25);a=actor();w=world();self.assertEqual('income_for_music' in a['forms'],mode in ('form','inhabited','return-decline'))
            if mode in ('form','inhabited','return-decline'):
                f=a['forms']['income_for_music'];b=f['historical_formation']['vocal_livelihood_basis'];self.assertEqual(b['vocal']['location'],'home');self.assertEqual(b['work']['location'],'workshop');self.assertTrue(historical_form_standing(materialize(a,w),f))
                state={'world':w,'actors':rt.ledger.actors(),'events':rt.ledger.events()}
                doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
                self.assertEqual(len(verify_admissions(doc,wit)),1)
                witness=wit['payload']['rows'][0];row=doc['payload']['rows'][0];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_VOCAL_LIVELIHOOD_SOURCE'):
                    native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                self.assertEqual(scratch,snapshot)
                bad=deepcopy(wit);del bad['payload']['rows'][0]['issued_psychological_evidence']['issued_vocal_livelihood_sources'];bad['sha256']=digest(bad['payload'])
                with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
                for field in ('historical_time_allocations','material_claims','public_history'):
                    cut=deepcopy(w);cut[field]=[]
                    self.assertFalse(historical_form_standing(materialize(a,cut),f),field)
                    self.assertFalse(any(q.get('project_id')=='livelihood' for o in compose(materialize(a,cut),actor_access(a,cut)).candidate_actions for q in o.get('practical_alternatives',[])))
                    with self.assertRaisesRegex(ValueError,'VOCAL_LIVELIHOOD_DESCENDANT_UNQUALIFIED_WORLD_SOURCE'):
                        require_vocal_livelihood_ancestry(cut,a,[{'kind':'ADD_FORM','formation_basis':{'source_form_refs':['income_for_music']}}])
                for field in ('vocal_coordination_practices','participation_history','evidence_paths','lived_genesis_episodes'):
                    cut=deepcopy(a);cut[field]=[];self.assertFalse(historical_form_standing(materialize(cut,w),f),field)
                    self.assertFalse(any(q.get('project_id')=='livelihood' for o in compose(materialize(cut,w),actor_access(cut,w)).candidate_actions for q in o.get('practical_alternatives',[])))
            rt.close();rt=runtime();ctl['phase']='later';res=rt.step('nadia');self.assertEqual(res['attempt'],'WORK' if mode in ('form','inhabited','return-decline') else 'WAIT');self.assertEqual(world()['accounts']['nadia'],.5 if mode in ('form','inhabited','return-decline') else .25)
            # No remembered sign treated as presently perceived. Actual REST
            # and elapsed time remove the transient performed-WORK sign.
            rt.step('nadia',requested_action='REST');rt.background(3)
            a,w=actor(),world();access=actor_access(a,w)
            self.assertFalse(any(c.get('kind')=='performed_work' for c in access.cues))
            comp=compose(materialize(a,w),access)
            self.assertEqual(any(q.get('project_id')=='livelihood' for o in comp.candidate_actions for q in o.get('practical_alternatives',[])),mode in ('inhabited','return-decline'))
            if mode in ('inhabited','return-decline'):
                for _ in range(4):rt.step('nadia',requested_action='REST')
                self.assertEqual(rt.step('nadia')['attempt'],'WORK');self.assertEqual(world()['accounts']['nadia'],.75)
                rt.step('nadia',requested_action='REST');self.assertEqual(rt.step('nadia')['attempt'],'WORK');self.assertEqual(world()['accounts']['nadia'],1.)
                # Exercise existing independent material transfer and body owners.
                ctl['phase']='buy';self.assertEqual(rt.step('nadia')['status'],'PERFORMED');self.assertEqual(world()['accounts']['nadia'],0.)
                self.assertEqual(world()['holdings']['nadia']['food'],1)
                before=actor()['body']['nutrition'];ctl['phase']='meal';self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
                self.assertGreater(actor()['body']['nutrition'],before);self.assertEqual(world()['holdings']['nadia']['food'],0)
                for _ in range(4):rt.step('nadia',requested_action='REST')
                self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertFalse(any(q.get('project_id')=='livelihood' for o in compose(materialize(actor(),world()),actor_access(actor(),world())).candidate_actions for q in o.get('practical_alternatives',[])))
                ctl['phase']='return'
                with patch.object(runtime_module,'admit',side_effect=observe):self.assertEqual(rt.step('nadia')['attempt'],'SING')
                state={'world':world(),'actors':rt.ledger.actors(),'events':rt.ledger.events()}
                doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
                self.assertEqual(len(verify_admissions(doc,wit)),2)
                a,w=actor(),world();self.assertIn('material_life_and_song',a['forms'])
                if True:
                    f=a['forms']['material_life_and_song'];basis=f['historical_formation'];use,=basis['exercised_formation_uses']
                    self.assertNotIn('vocal_reproduction_basis',basis)
                    self.assertEqual(use['source_form_ref'],'income_for_music');self.assertEqual(use['operation'],'WORK')
                    self.assertEqual(basis['cross_setting_exercised_formation_receipt']['operation'],'SING')
                    self.assertTrue(historical_form_standing(materialize(a,w),f))
                    for field in ('participation_history','evidence_paths','lived_genesis_episodes'):
                        cut=deepcopy(a);cut[field]=[v for v in cut[field] if v.get('event_ref',v.get('event'))!=use['event_ref']]
                        self.assertFalse(historical_form_standing(materialize(cut,w),f),field)
                        self.assertTrue(historical_form_standing(materialize(cut,w),a['forms']['income_for_music']),field)
                    # No specialized economic causal claim from generic source.
                    cut=deepcopy(w);cut['public_history']=[v for v in cut['public_history'] if v.get('primary_occurrence_cue_ref') not in use['received_sign_refs']]
                    self.assertTrue(historical_form_standing(materialize(a,cut),f))
                    print('GENERAL_SOURCE',use['operation'],use['location'],basis['cross_setting_exercised_formation_receipt']['location'], 'actor-cuts refused; world-exercise-cut not refused',flush=True)
                rt.close();rt=runtime();ctl['phase']='value-origin'
                if forged:
                    before=(deepcopy(world()),deepcopy(rt.ledger.actors()),deepcopy(rt.ledger.events()))
                    with self.assertRaisesRegex(InvalidDevelopment,'RECONSTITUTION_TARGET_ORIGIN_NOT_CITED'):rt.step('nadia')
                    self.assertEqual((world(),rt.ledger.actors(),rt.ledger.events()),before)
                    print('WRONG_TARGET_LOCAL_ORIGIN atomic refusal',flush=True);return
                with patch.object(runtime_module,'admit',side_effect=observe):self.assertEqual(rt.step('nadia')['attempt'],'SING')
                a,w=actor(),world();formed=True
                self.assertEqual('reconsider_two' in a['forms'],formed)
                if formed:
                    links=[q for q in a['links'] if q['source']=='reconsider_two']
                    self.assertEqual({q['target'] for q in links},{'income_for_music','material_life_and_song'})
                    self.assertEqual({q['target']:q['contexts'] for q in links},{'income_for_music':['workshop'],'material_life_and_song':['home']})
                    print('MULTI_EDGES',[(q['target'],q['relation'],q['contexts']) for q in links],flush=True)
                rt.close();rt=runtime();ctl['phase']='value-home'
                with patch.object(runtime_module,'admit',side_effect=observe):home=rt.step('nadia')
                print('VALUE_HOME',mode,home['attempt'],flush=True)
                self.assertEqual(home['attempt'],'WAIT')
                a,w=actor(),world();links={q['target']:q for q in a['links'] if q['source']=='reconsider_two'}
                self.assertEqual(links['income_for_music']['relation'],'INHIBITS')
                self.assertEqual(links['material_life_and_song']['relation'],'SUPPORTS' if mode=='inhabited' else 'INHIBITS')
                from um_sorok_organism.historical_formation import project_reconstitutive_relation_revisions
                if mode=='inhabited':
                    cut=deepcopy(a);row=links['material_life_and_song']['relational_history'][-1];ev=row['event']
                    cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=ev]
                    self.assertEqual(project_reconstitutive_relation_revisions(cut,links['material_life_and_song'])['relation'],'INHIBITS')
                # Refresh actual context by exercising the older original vocal project, not the revalued target.
                ctl['phase']='exercise';self.assertEqual(rt.step('nadia')['attempt'],'SING')
                rt.close();rt=runtime();ctl['phase']='renewed';self.assertEqual(rt.step('nadia')['attempt'],'SING' if mode=='inhabited' else 'WAIT')
                print('SELECTIVE_LOCAL_REVISION',mode,links['material_life_and_song']['relation'],links['income_for_music']['relation'],flush=True)
                for _ in range(4):rt.step('nadia',requested_action='REST')
                self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                # Independently performed work provides a current site-specific sign, not a simulated perception.
                for _ in range(4):rt.step('father',requested_action='REST')
                rt.step('father',requested_action='WORK')
                a,w=actor(),world();co=compose(materialize(a,w),actor_access(a,w));print('WORKSHOP_RECRUIT',mode,[q['id'] for q in co.recruited],flush=True)
                ctl['phase']='value-workshop';balance=w['accounts']['nadia'];work=rt.step('nadia');print('VALUE_WORKSHOP',mode,work['attempt'],world()['accounts']['nadia']-balance,flush=True)
                self.assertEqual(work['attempt'],'WAIT' if formed else 'WORK')
                self.assertEqual(world()['accounts']['nadia']-balance,0 if formed else .25)
            self.assertTrue(rt.verify()['valid']);state={'world':world(),'actors':rt.ledger.actors(),'events':rt.ledger.events()}
            self.assertFalse(wire_pending[0])
            if profile is not None:
                doc=wirecap.document(owner_state_sha256=digest(state));wit=wireobserver.document(doc,state)
                return state,doc,wit
            return state,None,None
        finally:rt.close()
