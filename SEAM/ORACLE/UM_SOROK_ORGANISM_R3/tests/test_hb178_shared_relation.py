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

class HB178_SharedRelation(unittest.TestCase):
    def test_actual_work_after_vocal_life(self):
        with TemporaryDirectory() as d:
            for scope_mode in ('decline','home-only','both'):
                with self.subTest(scope_mode=scope_mode):self.arm(str(Path(d)/scope_mode),'inhabited',scope_mode)

    def arm(self,db,mode,scope_mode):
        ctl={'phase':'signal','other':None,'project':None};offers=[]
        capture=WorkloadCapture(source_head='24743f158c3b8c7adbe8c32c270fd6685d77095c',fixture='POD77_VOCAL_LIVELIHOOD',sourcefree_fixture_attested=True)
        observer=AdmissionCapture(capture);native=runtime_module.admit;pending=[False]
        def observe(*args,**kw):
            if pending[0]:pending[0]=False;return observer.invoke(native,*args,**kw)
            return native(*args,**kw)
        def policy(task,p):
            aid=p.get('actor',{}).get('id');ph=ctl['phase']
            if task=='expression':return {'task':task,'speech':'There may be other things worth doing.','surface':'There may be other things worth doing.'} if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE' else {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid!='nadia':
                    if aid=='mother' and ph=='pressure':
                        return {'task':task,'action':'SPEAK','project_id':'speech:mother','speech_intent':'Offer a different judgment of what matters.'}
                    if aid=='father' and ph in ('pressure-work','work-revise'):
                        row,=[q for q in p['practical_options'] if q.get('project_id')=='work:father' and q.get('operation')=='WORK']
                        return {'task':task,'practical_option_id':row['option_id']}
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
                if ph=='renewed':
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='renewed-song' and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if ph in ('home-revise','home-revise2','portable','work-revise'):
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='portable-song' and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if ph in ('exercise','return'):
                    row,=[q for q in p['practical_options'] if q.get('operation')=='SING' and q.get('project_id')==ctl['project'] and q.get('grounds_status')!='CURRENT_PLURAL_VOCAL_INVITATION']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='work':
                    row,=[q for q in p['practical_options'] if q.get('project_id')=='work-seed' and q.get('operation')=='WORK']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='later':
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
                    rows=p.get('historically_possible_vocal_reproduction_sources',[]);self.assertEqual(len(rows),1)
                    if mode=='inhabited':
                        b,=rows;e=p['experience']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'material_life_and_song','kind':'MEDIATOR','content':'Song within a materially sustained life need not be a wage activity','cues':['sing'],'enables':['SING'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[b['vocal']['own_sign_ref']],'prior_episode_refs':[b[k]['episode_ref'] for k in ('work','purchase','meal')],'source_form_refs':[b['livelihood_form_ref']],'vocal_reproduction_source_ref':b['id']},'new_undertaking':{'id':'renewed-song','object':'Continue singing for its own significance','motive':'Enjoy cultural activity within material life','means':['SING'],'priority':.8}}]
                if ph=='renewed' and 'portable_song' not in p.get('actor_forms',{}):
                    e=p['experience'];q=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_sing' and c.get('source_actor')=='nadia')
                    cs=cs+[{'kind':'ADD_FORM','form':{'id':'portable_song','kind':'MEDIATOR','content':'Song as a personally valued activity across home and work','cues':['sing','work'],'enables':['SING'],'scope':{'locations':['home','workshop']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['id']],'prior_episode_refs':[ctl['work_origin']],'source_form_refs':[]},'new_undertaking':{'id':'portable-song','object':'Sing in different places of my life','motive':'Express a valued cultural activity','means':['SING'],'priority':.9}}]
                if ph in ('home-revise','work-revise','home-revise2'):
                    rows=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[]) if q['basis'].get('source_form_ref')=='reconsider_carriers' and q['basis'].get('target_form_ref')=='portable_song']
                    if rows:
                        ctl.setdefault('shared_offers',[]).append((ph,deepcopy(rows)))
                        wanted=(ph=='home-revise' and scope_mode in ('home-only','both') or ph=='work-revise' and scope_mode=='both' or ph=='home-revise2' and scope_mode=='both')
                        if wanted and ph not in ctl.get('revised',[]):
                            row,=rows;self.assertEqual(row['basis']['shared_origin_contexts'],['home','workshop']);self.assertEqual(row['basis']['contexts'],[p['experience']['location']]);ctl.setdefault('revised',[]).append(ph)
                            cs=cs+[{'kind':'REVALUE_RELATION','relation_id':row['basis']['relation_ref'],'reconstitution_basis_ref':row['basis_ref'],'new_relation':'INHIBITS' if ph=='home-revise2' else 'SUPPORTS'}]
                if ph=='pressure':
                    e=p['experience'];signs=[c for c in e['perceived_cues'] if c.get('source_actor')=='mother' and c.get('kind') not in ('coactor_present','material_object_present','public_notice_visible','visitor_vocal_partner')]
                    if signs:
                        ctl['pressure_receipt']=deepcopy(signs)
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'reconsider_carriers','kind':'MEDIATOR','content':'The established portable song undertaking can be reconsidered.','cues':['work','sing'],'enables':[],'scope':{'locations':['home','workshop']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':ctl['carrier_origins'],'source_form_refs':['portable_song']},'source_links':[{'source_form_ref':'portable_song','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
                if ph=='work':
                    rows=p.get('historically_possible_vocal_livelihood_sources',[]);offers.extend(deepcopy(rows))
                    if rows and mode!='decline':
                        b,=rows;e=p['experience'];ref=b['work']['sign_ref']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'income_for_music','kind':'MEDIATOR','content':'Working to sustain a life in which music still matters','cues':['work'],'enables':['WORK'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[ref],'prior_episode_refs':[b['vocal']['episode_ref']],'source_form_refs':[],'vocal_livelihood_source_ref':b['id'] if mode!='forge' else 'invented',**({'vocal_livelihood_recruitment_mode':'INHABITED_LOCAL_CONTEXT'} if mode in ('inhabited','return-decline') else {})},'new_undertaking':{'id':'livelihood','object':'Sustain time for music','motive':'A material way to maintain the possibility of music','means':['WORK'],'priority':.7}}]
            return {'task':task,'candidates':cs}
        def dispatch(task,p):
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
            parents[0]['projects'].append({'id':'work:father','object':'Work independently','means':['WORK'],'priority':.3,'status':'active'});parents[0]['projects'].append({'id':'purchase:father','object':'Buy food','means':['BUY_FOOD'],'priority':.3,'status':'active'})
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
                a,w=actor(),world();self.assertEqual('material_life_and_song' in a['forms'],mode=='inhabited')
                if mode=='inhabited':
                    f=a['forms']['material_life_and_song'];b=f['historical_formation']['vocal_reproduction_basis']
                    self.assertTrue(historical_form_standing(materialize(a,w),f))
                    witness=wit['payload']['rows'][-1];row=doc['payload']['rows'][-1];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                    with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_VOCAL_REPRODUCTION_SOURCE'):
                        native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                    self.assertEqual(scratch,snapshot)
                    bad=deepcopy(wit);del bad['payload']['rows'][-1]['issued_psychological_evidence']['issued_vocal_reproduction_sources'];bad['sha256']=digest(bad['payload'])
                    with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
                    cut=deepcopy(w);cut['material_claims']=[c for c in cut['material_claims'] if c.get('clock')!=b['purchase']['clock']-1 or c.get('buyer')!='nadia']
                    self.assertFalse(historical_form_standing(materialize(a,cut),f))
                    self.assertTrue(historical_form_standing(materialize(a,cut),a['forms']['income_for_music']))
                    cut=deepcopy(w);cut['public_history']=[c for c in cut['public_history'] if c.get('primary_occurrence_cue_ref')!=b['meal']['sign_ref']]
                    self.assertFalse(historical_form_standing(materialize(a,cut),f))
                    self.assertTrue(historical_form_standing(materialize(a,cut),a['forms']['income_for_music']))
                    cut=deepcopy(a);cut['participation_history']=[q for q in cut['participation_history'] if q.get('event_ref')!=b['meal']['event_ref']]
                    self.assertFalse(historical_form_standing(materialize(cut,w),f))
                    self.assertTrue(historical_form_standing(materialize(cut,w),a['forms']['income_for_music']))
                ctl['work_origin']=next(q['id'] for q in actor()['lived_genesis_episodes'] if q.get('location')=='workshop' and q.get('actor_felt_attempt')=='WORK')
                rt.close();rt=runtime();ctl['phase']='renewed';self.assertEqual(rt.step('nadia')['attempt'],'SING')
                a,w=actor(),world();forms=a['forms'];origins=[ctl['work_origin']]
                for fid in ('portable_song',):
                    h=forms[fid]['historical_formation'];origin=next(e for e in a['lived_genesis_episodes'] if e['event_ref']==h['event'] and e['experience_ref']==h['experience_ref']);origins.append(origin['id'])
                ctl['carrier_origins']=origins;ctl['phase']='pressure'
                # An independently chosen utterance, not a scripted truth about the speaker's mind.
                clock=world()['clock'];rt.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'HB177 explicit directional acoustic and visual conditions','paths':[{'observer':'nadia','source_actor':'mother','location':'home','from_clock':clock,'through_clock':clock+20,'hearing':True,'sound_path':'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'}]})
                self.assertEqual(rt.step('mother')['attempt'],'SPEAK');self.assertTrue(ctl.get('pressure_receipt'))
                from um_sorok_organism.relational_metabolism import qualified_relation_links,situated_relation_links,link_ref
                def get_edge(a):
                    link,=[q for q in a['links'] if q.get('source')=='reconsider_carriers' and q.get('historically_reconstitutive_edge')]
                    return link
                def relations(a):
                    edge=get_edge(a);rows=[q for q in qualified_relation_links(a) if link_ref(q)==edge['id']];self.assertEqual(len(rows),1)
                    return [situated_relation_links(rows,site)[0]['relation'] for site in ('home','workshop')]
                a,w=actor(),world();edge=get_edge(a);identity=edge['id'];origin=deepcopy(edge['origin']);self.assertEqual(edge['contexts'],['home','workshop']);self.assertEqual(relations(a),['INHIBITS','INHIBITS'])
                self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['portable_song']))
                def reject_adverse(a,experience,event,candidates,**kw):
                    matches=[q for q in candidates if q.get('kind')=='REVALUE_RELATION' and q.get('relation_id')==identity]
                    if matches:
                        c,=matches;bad=deepcopy(a);snap=deepcopy(bad);wrong='workshop' if experience['location']=='home' else 'home'
                        with self.assertRaises(InvalidDevelopment):native(bad,experience,event,[{**c,'contexts':[wrong]}],**kw)
                        self.assertEqual(bad,snap)
                        noissuer={**kw,'issued_relation_revisions':[]}
                        with self.assertRaises(InvalidDevelopment):native(bad,experience,event,[c],**noissuer)
                        self.assertEqual(bad,snap)
                        ctl.setdefault('adverses',[]).append(event)
                    return native(a,experience,event,candidates,**kw)
                rt.close();rt=runtime();ctl['phase']='home-revise'
                with patch.object(runtime_module,'admit',side_effect=reject_adverse):first=rt.step('nadia')
                print('HOME REVISION',scope_mode,first['attempt'],ctl.get('revised'),relations(actor()),flush=True)
                self.assertEqual(first['attempt'],'WAIT');self.assertEqual(relations(actor()),['INHIBITS' if scope_mode=='decline' else 'SUPPORTS','INHIBITS'])
                rt.close();rt=runtime();ctl['phase']='portable';home=rt.step('nadia')
                print('HOME EFFECT',scope_mode,home['attempt'],home['status'],flush=True)
                self.assertEqual((home['attempt'],home['status']),('WAIT' if scope_mode=='decline' else 'SING','PERFORMED'))
                if scope_mode=='both':
                    ctl['phase']='home-revise2'
                    with patch.object(runtime_module,'admit',side_effect=reject_adverse):h2=rt.step('nadia')
                    print('HOME SECOND REVISION',h2['attempt'],ctl.get('revised'),relations(actor()),flush=True)
                    self.assertEqual(h2['attempt'],'SING');self.assertEqual(relations(actor()),['INHIBITS','INHIBITS'])
                    rt.close();rt=runtime();ctl['phase']='portable';self.assertEqual(rt.step('nadia')['attempt'],'WAIT')
                ctl['phase']='plain'
                for _ in range(5):rt.step('nadia',requested_action='REST')
                self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                for _ in range(5):rt.step('father',requested_action='REST')
                ctl['phase']='work-revise'
                with patch.object(runtime_module,'admit',side_effect=reject_adverse):self.assertEqual(rt.step('father')['attempt'],'WORK')
                print('WORKSHOP REVISION',scope_mode,ctl.get('revised'),relations(actor()),flush=True)
                rt.close();rt=runtime();ctl['phase']='portable';res=rt.step('nadia')
                print('WORKSHOP EFFECT',scope_mode,res['attempt'],res['status'],relations(actor()),flush=True)
                self.assertEqual((res['attempt'],res['status']),('SING' if scope_mode=='both' else 'WAIT','PERFORMED'))
                a=actor();e=get_edge(a);self.assertEqual(e['id'],identity);self.assertEqual(e['origin'],origin);self.assertEqual(e['relation'],'INHIBITS');self.assertEqual(e['contexts'],['home','workshop']);self.assertFalse(e.get('relational_history'))
                self.assertEqual(len(e.get('contextual_revaluations',[])),3 if scope_mode=='both' else 1 if scope_mode=='home-only' else 0)
                self.assertEqual(len(ctl.get('adverses',[])),len(e.get('contextual_revaluations',[])))
                if scope_mode=='both':
                    h1,h2,wr=e['contextual_revaluations'];self.assertEqual(h2['basis']['prior_revision_ref'],h1['id']);self.assertIsNone(wr['basis']['prior_revision_ref']);self.assertEqual(relations(a),['INHIBITS','SUPPORTS'])
                    for rev,want in ((h1,['INHIBITS','SUPPORTS']),(h2,['SUPPORTS','SUPPORTS']),(wr,['INHIBITS','INHIBITS'])):
                        cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=rev['event_ref']];self.assertEqual(relations(cut),want);self.assertTrue(historical_form_standing(materialize(cut,world()),cut['forms']['portable_song']))
                    # A forged site, even if the digests are recomputed, cannot borrow the local receipt.
                    from um_sorok_organism.types import stable_id
                    cut=deepcopy(a);rev=get_edge(cut)['contextual_revaluations'][-1];rev['location']='home';rev['basis']['contexts']=['home'];rev['basis']['shared_site_witness']['location']='home';rev['basis_ref']=stable_id('reconstitutive_relation_revision_basis',rev['basis']);rev['id']=stable_id('reconstitutive_relation_revision',{'basis_ref':rev['basis_ref'],'new_relation':rev['new_relation']});self.assertEqual(relations(cut),['INHIBITS','INHIBITS'])
                self.assertTrue(rt.verify()['valid'])

            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
