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

class VocalLivelihood(unittest.TestCase):
    def test_actual_work_after_vocal_life(self):
        with TemporaryDirectory() as d:
            for mode in ('form','inhabited','return-decline','decline','forge','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/mode),mode)

    def arm(self,db,mode):
        ctl={'phase':'signal','other':None,'project':None};offers=[]
        capture=WorkloadCapture(source_head='24743f158c3b8c7adbe8c32c270fd6685d77095c',fixture='POD77_VOCAL_LIVELIHOOD',sourcefree_fixture_attested=True)
        observer=AdmissionCapture(capture);native=runtime_module.admit;pending=[False]
        def observe(*args,**kw):
            if pending[0]:pending[0]=False;return observer.invoke(native,*args,**kw)
            return native(*args,**kw)
        def policy(task,p):
            aid=p.get('actor',{}).get('id');ph=ctl['phase']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid!='nadia':
                    if aid=='father' and ph=='local-song':
                        row,=[q for q in p['practical_options'] if q.get('project_id')=='voice:father' and q.get('operation')=='SING']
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
                if ph=='local-probe':return {'task':task,'action':'SING'}
                if ph=='after-revision':
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='livelihood' and q.get('operation')=='WORK']
                    self.assertEqual(bool(rows),mode=='revise')
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                    row,=[q for q in p['practical_options'] if q.get('project_id')==ctl['project'] and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='revise':
                    row,=[q for q in p['practical_options'] if q.get('project_id')==ctl['project'] and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph in ('defer-work','defer-song','use-relation'):
                    sing,=[q for q in p['practical_options'] if q.get('project_id')==ctl['project'] and q.get('operation')=='SING']
                    work,=[q for q in p['practical_options'] if q.get('project_id')=='livelihood' and q.get('operation')=='WORK']
                    if ph=='defer-work':return {'task':task,'practical_option_id':sing['option_id'],'defer_course_option_id':work['option_id']}
                    if ph=='defer-song':return {'task':task,'practical_option_id':work['option_id'],'defer_course_option_id':sing['option_id']}
                    rows=[r for r in sing.get('interactivity_currents',[]) if r.get('course_relation_kind')=='MATERIAL_CULTURAL_USE_TIME']
                    self.assertEqual(bool(rows),mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline'))
                    return {'task':task,'practical_option_id':sing['option_id'],'interactivity_relation_ref':rows[0]['relation_ref']} if rows else {'task':task,'practical_option_id':work['option_id']}
                if ph=='buy':
                    row,=[q for q in p['practical_options'] if q.get('project_id')=='buy-seed' and q.get('operation')=='BUY_FOOD']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='meal':return {'task':task,'action':'EAT'}
                if ph=='renewed':
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='renewed-song' and q.get('operation')=='SING']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if ph in ('exercise','return'):
                    row,=[q for q in p['practical_options'] if q.get('operation')=='SING' and q.get('project_id')==ctl['project'] and q.get('grounds_status')!='CURRENT_PLURAL_VOCAL_INVITATION']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph=='work':
                    row,=[q for q in p['practical_options'] if q.get('project_id')=='work-seed' and q.get('operation')=='WORK']
                    return {'task':task,'practical_option_id':row['option_id']}
                if ph in ('later','obstruction'):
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
                if ph=='local-probe':
                    cs=cs+p.get('historically_possible_ordinary_context_transfers',[])
                if ph=='defer-song':
                    rows=[r for r in p.get('historically_possible_interactivity_relations',[]) if r.get('course_relation_kind')=='MATERIAL_CULTURAL_USE_TIME'];self.assertEqual(len(rows),1)
                    if mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline'):cs=cs+[{'kind':'ACQUIRE_INTERACTIVITY_RELATION','basis':rows[0],'personal_sense':'Working can sustain music yet uses time and bodily effort also wanted for song; neither has disappeared.'}]
                if ph=='obstruction':
                    rows=p.get('historically_possible_material_cultural_reconstitutions',[]);self.assertEqual(len(rows),1)
                    b,=rows;self.assertEqual(b['source_kind'],'LIVED_LIVELIHOOD_OBSTRUCTION');e=p['experience']
                    if mode=='obstruction':
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'blocked_livelihood','kind':'TENSION','content':'The activity on which my cultural life partly depends is not always available.','cues':['work'],'enables':[],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[b['current_sign_ref']],'prior_episode_refs':b['prior_episode_refs'],'source_form_refs':[b['livelihood_form_ref']],'material_cultural_reconstitution_ref':b['id']},'source_links':[{'source_form_ref':b['livelihood_form_ref'],'relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
                if ph=='use-relation':
                    rows=p.get('historically_possible_material_cultural_reconstitutions',[])
                    self.assertEqual(bool(rows),mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline'))
                    if mode in ('reconstitute','revise','revise-decline'):
                        b,=rows;e=p['experience']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'song_is_not_only_material_maintenance','kind':'TENSION','content':'The pursuit that gives work its meaning can also limit work; song is not merely a means of subsistence.','cues':['sing'],'enables':[],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[b['current_sign_ref']],'prior_episode_refs':b['prior_episode_refs'],'source_form_refs':[b['livelihood_form_ref']],'material_cultural_reconstitution_ref':b['id']},'source_links':[{'source_form_ref':b['livelihood_form_ref'],'relation':'INHIBITS','direction':'FROM_NEW_FORM'}]}]
                if ph=='revise':
                    rows=[r for r in p.get('historically_possible_reconstitutive_relation_revisions',[]) if r['basis'].get('source_form_ref')=='song_is_not_only_material_maintenance'];self.assertEqual(len(rows),1)
                    if mode=='revise':
                        b,=rows;cs=cs+[{'kind':'REVALUE_RELATION','relation_id':b['basis']['relation_ref'],'reconstitution_basis_ref':b['basis_ref'],'new_relation':'SUPPORTS'}]
                if ph=='return':
                    rows=p.get('historically_possible_vocal_reproduction_sources',[]);self.assertEqual(len(rows),1)
                    if mode=='inhabited':
                        b,=rows;e=p['experience']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'material_life_and_song','kind':'MEDIATOR','content':'Song within a materially sustained life need not be a wage activity','cues':['sing'],'enables':['SING'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[b['vocal']['own_sign_ref']],'prior_episode_refs':[b[k]['episode_ref'] for k in ('work','purchase','meal')],'source_form_refs':[b['livelihood_form_ref']],'vocal_reproduction_source_ref':b['id']},'new_undertaking':{'id':'renewed-song','object':'Continue singing for its own significance','motive':'Enjoy cultural activity within material life','means':['SING'],'priority':.8}}]
                if ph=='work':
                    rows=p.get('historically_possible_vocal_livelihood_sources',[]);offers.extend(deepcopy(rows))
                    if rows and mode!='decline':
                        b,=rows;e=p['experience'];ref=b['work']['sign_ref']
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'income_for_music','kind':'MEDIATOR','content':'Working to sustain a life in which music still matters','cues':['work'],'enables':['WORK'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[ref],'prior_episode_refs':[b['vocal']['episode_ref']],'source_form_refs':[],'vocal_livelihood_source_ref':b['id'] if mode!='forge' else 'invented',**({'vocal_livelihood_recruitment_mode':'INHABITED_LOCAL_CONTEXT'} if mode in ('inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline') else {})},'new_undertaking':{'id':'livelihood','object':'Sustain time for music','motive':'A material way to maintain the possibility of music','means':['WORK'],'priority':.7}}]
            return {'task':task,'candidates':cs}
        def dispatch(task,p):
            if mode in ('form','inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline') and task=='development' and ((p.get('historically_possible_vocal_livelihood_sources') and ctl['phase']=='work') or (p.get('historically_possible_vocal_reproduction_sources') and ctl['phase']=='return') or (p.get('historically_possible_interactivity_relations') and ctl['phase']=='defer-song') or (p.get('historically_possible_material_cultural_reconstitutions') and ctl['phase'] in ('use-relation','obstruction')) or (p.get('historically_possible_reconstitutive_relation_revisions') and ctl['phase']=='revise')):
                out=capture.invoke(CallbackLLMProvider(policy),task,p);pending[0]=True;return out
            return policy(task,p)
        def runtime():return ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(dispatch)))
        rt=runtime()
        def actor():return rt.ledger.actor('nadia')[1]
        def world():return rt.ledger.world()[1]
        try:
            parents=[adult('father','Father'),adult('mother','Mother')]
            for a in parents:a['projects']=[{'id':'speech:'+a['id'],'object':'ordinary vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
            parents[0]['projects'].append({'id':'voice:father','object':'Sing','means':['SING'],'priority':.3,'status':'active'})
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
            self.assertEqual(world()['accounts']['nadia'],.25);a=actor();w=world();self.assertEqual('income_for_music' in a['forms'],mode in ('form','inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline'))
            if mode in ('form','inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline'):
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
            rt.close();rt=runtime();ctl['phase']='later';res=rt.step('nadia');self.assertEqual(res['attempt'],'WORK' if mode in ('form','inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline') else 'WAIT');self.assertEqual(world()['accounts']['nadia'],.5 if mode in ('form','inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline') else .25)
            # No remembered sign treated as presently perceived. Actual REST
            # and elapsed time remove the transient performed-WORK sign.
            rt.step('nadia',requested_action='REST');rt.background(3)
            a,w=actor(),world();access=actor_access(a,w)
            self.assertFalse(any(c.get('kind')=='performed_work' for c in access.cues))
            comp=compose(materialize(a,w),access)
            self.assertEqual(any(q.get('project_id')=='livelihood' for o in comp.candidate_actions for q in o.get('practical_alternatives',[])),mode in ('inhabited','return-decline','interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline','obstruction','obstruction-decline'))
            if mode in ('obstruction','obstruction-decline'):
                notice=rt.register_sourcefree_work_regime({'site':'workshop','controller':'workshop_steward','eligible_workers':['nadia'],'delegates':['father'],'source_ref':'fixture:work-access','grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO'})['terms_notice_ref']
                self.assertEqual(rt.step('nadia',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                self.assertLess(actor()['body']['language'],.28)
                self.assertFalse(world()['work_regimes']['workshop']['contracts'])
                ctl['phase']='obstruction'
                with patch.object(runtime_module,'admit',side_effect=observe):res=rt.step('nadia')
                self.assertEqual(res['attempt'],'WORK');self.assertEqual(res['status'],'BLOCKED')
                self.assertEqual(world()['accounts']['nadia'],.5)
                self.assertTrue(actor()['labor_dependency_encounters'])
                a,w=actor(),world();formed=mode=='obstruction';self.assertEqual('blocked_livelihood' in a['forms'],formed)
                state={'world':w,'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state);self.assertEqual(len(verify_admissions(doc,wit)),2)
                if formed:
                    f=a['forms']['blocked_livelihood'];b=f['historical_formation']['material_cultural_reconstitution_basis'];self.assertTrue(historical_form_standing(materialize(a,w),f))
                    for field in ('work_obstructions',):
                        cut=deepcopy(w);cut['work_regimes']['workshop'][field]=[]
                        self.assertFalse(historical_form_standing(materialize(a,cut),f));self.assertTrue(historical_form_standing(materialize(a,cut),a['forms']['income_for_music']))
                    cut=deepcopy(a);cut['labor_dependency_encounters']=[];self.assertFalse(historical_form_standing(materialize(cut,w),f))
                    witness=wit['payload']['rows'][-1];row=doc['payload']['rows'][-1];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                    with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_MATERIAL_CULTURAL_RECONSTITUTION'):
                        native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                    self.assertEqual(scratch,snapshot)
                rt.close();rt=runtime();ctl['phase']='later';res=rt.step('nadia');self.assertEqual(res['attempt'],'WAIT' if formed else 'WORK');self.assertEqual(world()['accounts']['nadia'],.5)
                self.assertTrue(rt.verify()['valid']);return
            if mode in ('interactivity','interactivity-decline','reconstitute','reconstitute-decline','revise','revise-decline'):
                for _ in range(4):rt.step('nadia',requested_action='REST')
                ctl['phase']='local-song';self.assertEqual(rt.step('father')['attempt'],'SING')
                rt.step('mother',requested_action='REST');ctl['phase']='local-probe';self.assertEqual(rt.step('nadia')['attempt'],'SING')
                rt.step('mother',requested_action='REST');ctl['phase']='defer-work';self.assertEqual(rt.step('nadia')['attempt'],'SING')
                ctl['phase']='defer-song'
                with patch.object(runtime_module,'admit',side_effect=observe):self.assertEqual(rt.step('nadia')['attempt'],'WORK')
                a,w=actor(),world();p=next(p for p in a['projects'] if p['id']=='livelihood');self.assertEqual(bool(p.get('interactivity_relations')),mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline'))
                state={'world':w,'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state);self.assertEqual(len(verify_admissions(doc,wit)),2)
                if mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline'):
                    b=p['interactivity_relations'][0]['basis'];self.assertEqual(b['earlier_reverse_allocation']['operation'],'SING');self.assertEqual(b['current_allocation']['operation'],'WORK')
                    def has_relation(a,w):
                        return any(r.get('course_relation_kind')=='MATERIAL_CULTURAL_USE_TIME' for o in compose(materialize(a,w),actor_access(a,w)).candidate_actions for q in o.get('practical_alternatives',[]) for r in q.get('interactivity_currents',[]))
                    self.assertTrue(has_relation(a,w))
                    cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q.get('event')!=b['earlier_reverse_allocation']['receipt']['event_ref']];self.assertFalse(has_relation(cut,w))
                    cut=deepcopy(w);claim=next(c for c in cut['material_claims'] if c.get('worker')=='nadia' and c['clock']==b['work']['clock']-1);claim['wage']=0;claim['wage_unpaid']=claim['wage_due'];self.assertFalse(has_relation(a,cut))
                    witness=wit['payload']['rows'][-1];row=doc['payload']['rows'][-1];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                    with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_MATERIAL_CULTURAL_INTERACTIVITY'):
                        native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                    self.assertEqual(scratch,snapshot)
                rt.close();rt=runtime();ctl['phase']='use-relation'
                with patch.object(runtime_module,'admit',side_effect=observe):self.assertEqual(rt.step('nadia')['attempt'],'SING' if mode in ('interactivity','reconstitute','reconstitute-decline','revise','revise-decline') else 'WORK')
                if mode in ('reconstitute','reconstitute-decline','revise','revise-decline'):
                    a,w=actor(),world();self.assertEqual('song_is_not_only_material_maintenance' in a['forms'],mode in ('reconstitute','revise','revise-decline'))
                    state={'world':w,'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state);self.assertEqual(len(verify_admissions(doc,wit)),3)
                    comp=compose(materialize(a,w),actor_access(a,w))
                    self.assertEqual('income_for_music' in comp.reached_inhibited_form_refs,mode in ('reconstitute','revise','revise-decline'))
                    if mode in ('reconstitute','revise','revise-decline'):
                        f=a['forms']['song_is_not_only_material_maintenance'];h=f['historical_formation'];b=h['material_cultural_reconstitution_basis']
                        self.assertTrue(historical_form_standing(materialize(a,w),f));self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['income_for_music']))
                        cut=deepcopy(a);p=next(p for p in cut['evidence_paths'] if p['event']==b['receiving']['event_ref']);p.pop('material_cultural_relation_exercise')
                        self.assertFalse(historical_form_standing(materialize(cut,w),f));self.assertTrue(historical_form_standing(materialize(cut,w),a['forms']['income_for_music']))
                        cut=deepcopy(w);cut['public_history']=[p for p in cut['public_history'] if p.get('primary_occurrence_cue_ref')!=b['current_sign_ref']]
                        self.assertFalse(historical_form_standing(materialize(a,cut),f));self.assertTrue(historical_form_standing(materialize(a,cut),a['forms']['income_for_music']))
                        witness=wit['payload']['rows'][-1];row=doc['payload']['rows'][-1];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                        with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_MATERIAL_CULTURAL_RECONSTITUTION'):
                            native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                        self.assertEqual(scratch,snapshot)
                if mode in ('revise','revise-decline'):
                    rt.close();rt=runtime();ctl['phase']='revise'
                    with patch.object(runtime_module,'admit',side_effect=observe):self.assertEqual(rt.step('nadia')['attempt'],'SING')
                    a,w=actor(),world();c=materialize(a,w);comp=compose(c,actor_access(a,w))
                    link,=[l for l in c.links if l.get('source')=='song_is_not_only_material_maintenance' and l.get('target')=='income_for_music']
                    self.assertEqual(link['relation'],'SUPPORTS' if mode=='revise' else 'INHIBITS')
                    self.assertEqual('income_for_music' in comp.reached_inhibited_form_refs,mode=='revise-decline')
                    self.assertTrue(all(historical_form_standing(c,a['forms'][f]) for f in ('income_for_music','song_is_not_only_material_maintenance')))
                    state={'world':w,'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state);self.assertEqual(len(verify_admissions(doc,wit)),4)
                    if mode=='revise':
                        rev=link['relational_history'][0]['reconstitutive_revision'];r=rev['basis']['material_cultural_revision_receipt']['receipt']
                        cut=deepcopy(w);cut['public_history']=[p for p in cut['public_history'] if p.get('primary_occurrence_cue_ref')!=r['own_sign_ref']]
                        old,=[l for l in materialize(a,cut).links if l['id']==link['id']];self.assertEqual(old['relation'],'INHIBITS');self.assertFalse(old['relational_history'])
                        cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=r['event_ref']]
                        old,=[l for l in materialize(cut,w).links if l['id']==link['id']];self.assertEqual(old['relation'],'INHIBITS')
                        witness=wit['payload']['rows'][-1];row=doc['payload']['rows'][-1];scratch=deepcopy(witness['actor_before']);snapshot=deepcopy(scratch)
                        with self.assertRaisesRegex(InvalidDevelopment,'RECONSTITUTIVE_RELATION_REVISION_UNISSUED'):
                            native(scratch,row['packet']['experience'],witness['event_ref'],row['proposal']['candidates'])
                        self.assertEqual(scratch,snapshot)
                    rt.close();rt=runtime();ctl['phase']='after-revision';before=world()['accounts']['nadia'];self.assertEqual(rt.step('nadia')['attempt'],'WORK' if mode=='revise' else 'SING');self.assertEqual(world()['accounts']['nadia'],before+(.25 if mode=='revise' else 0))
                self.assertTrue(rt.verify()['valid']);return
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
                rt.close();rt=runtime();ctl['phase']='renewed';self.assertEqual(rt.step('nadia')['attempt'],'SING' if mode=='inhabited' else 'WAIT')
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
