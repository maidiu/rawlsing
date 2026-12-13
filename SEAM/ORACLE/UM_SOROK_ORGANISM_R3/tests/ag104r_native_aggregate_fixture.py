"""AG104-R recursive: actual independently refunctioned receptive act becomes child-local relational reconstitution."""
import json, tempfile, unittest, copy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.mediated_efficacy import qualified_project_exercise_basis
from um_sorok_organism.historical_formation import _receiving_exercise
T=unittest.TestCase()

def arm(db, mode, admit=True, forged=False, recruitment_mode="INHABITED_LOCAL_CONTEXT", patched=True, mother_admit=True, mother_elect=True, alternative_child=False, source_patch=False, child_reconstitute=True):
    ctl={'phase':'signal','other':None,'pid':None};offers=[];later_options=[];mother_offers=[];mother_options=[];child_reconstitution=[];child_recruit_options=[]
    def model(task,p):
        aid=p.get('actor',{}).get('id')
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='prospective_course_election':
            rows=[r['option']['option_id'] for r in p['options'] if r['scope']=='ORDINARY_OWN' and r['option']['project_ref']==ctl['pid']]
            T.assertEqual(len(rows),1)
            return {'task':task,'selected_option_ids':rows if mode=='native' else []}
        if task=='actor_attempt':
            if aid!='nadia':
                if aid=='mother' and ctl['phase']=='mother_receive':
                    rows=[q for q in p['practical_options'] if q.get('operation')=='ORIENT' and q.get('project_id')=='speech:mother']
                    mother_options.extend(copy.deepcopy(rows))
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows and mother_elect else {'task':task,'action':'WAIT'}
                if p.get('requesting_actor'):
                    rows=[q for q in p.get('practical_options',[]) if q.get('operation')=='SPEAK' and q.get('project_id')=='speech:'+aid]
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'SPEAK' if p.get('requesting_actor') else 'REST'}
            ph=ctl['phase']
            if ph=='child_after_mother':
                rows=[q for q in p['options'] if q.get('action')=='SING' and 'ordinary_play' in q.get('basis',[])];child_recruit_options.extend(copy.deepcopy(rows))
                return {'task':task,'action':'SING' if rows else 'WAIT'}
            if ph=='intervening_wait':return {'task':task,'action':'WAIT'}
            if ph=='recover':return {'task':task,'action':'REST'}
            if ph=='formed_later':
                rows=[q for q in p['options'] if q.get('action')=='SING' and 'ordinary_play' in q.get('basis',[])];later_options.extend(copy.deepcopy(rows))
                return {'task':task,'action':'SING' if rows or (alternative_child and any(q.get('action')=='SING' for q in p['options'])) else 'WAIT'}
            if ph=='signal':
                if ctl['other'] is None:return {'task':task,'action':'SIGNAL'}
                rows=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']==ctl['other']]
                T.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
            if ph=='trial':
                rows=[q for q in p['possible_end_trials'] if q.get('historical_ordinary_vocal_basis_ref')];T.assertEqual(len(rows),1)
                return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
            if ph in ('exercise','receive'):
                rows=[q for q in p['practical_options'] if q['operation']=='SING' and q.get('project_id')==ctl['pid'] and q.get('grounds_status')!='CURRENT_PLURAL_VOCAL_INVITATION']
                T.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':'SING'}
        if task=='development':
            if aid!='nadia':
                if aid=='mother' and ctl['phase']=='formed_later':
                    rows=p.get('historically_possible_productive_witness_reorganizations',[])
                    mother_offers.extend(copy.deepcopy(rows))
                    return {'task':task,'candidates':rows if mother_admit else []}
                return {'task':task,'candidates':[]}
            cs=p.get('historically_possible_social_vocal_development',[])
            if ctl['phase']=='mother_receive':
                e=p['experience'];signs=[q for q in e.get('perceived_cues',[]) if q.get('kind')=='performed_orient' and q.get('source_actor')=='mother']
                source=p.get('actor_forms',{}).get('ordinary_play')
                if signs and source and child_reconstitute:
                    prior=source['historical_formation']['aggregate_practice_basis']['receiving_episode_ref']
                    T.assertIn(prior,[q['id'] for q in p['recent_personally_lived_genesis_witnesses_analyst_only']])
                    sign=signs[0];cand={'kind':'ADD_FORM','form':{'id':'receptive_context','kind':'PRACTICE','content':'a familiar movement takes on new significance amid another person turning','cues':['orient'],'enables':[],'scope':{'locations':[e['location']]},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[prior],'source_form_refs':['ordinary_play']},'source_links':[{'source_form_ref':'ordinary_play','direction':'FROM_NEW_FORM','relation':'RECRUITS'}]};child_reconstitution.append(copy.deepcopy(cand));cs=cs+[cand]

            if ctl['phase']=='receive':
                rows=[r for r in p.get('historically_possible_aggregate_practice_formations',[]) if r['source_operation']=='SING'];offers.extend(copy.deepcopy(rows))
                if rows and admit:
                    q,=rows;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                    cs=cs+[{'kind':'ADD_FORM','form':{'id':'ordinary_play','kind':'PRACTICE',
                        'content':'the familiar movement opens into a pleasing vocal play','cues':[sign['kind']],
                        'enables':['SING'],'scope':{'locations':[q['location']]},'access':'tacit'},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                        'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],
                        'aggregate_practice_basis_ref':'invented' if forged else q['id'],'aggregate_recruitment_mode':recruitment_mode}}]

            if ctl['phase']=='own':
                cs=cs+[q for q in p.get('historically_possible_genetic_ends',[]) if q.get('productive_vocal_basis',{}).get('source_route')=='ORDINARY_RESPONSIVE_COORDINATION_THEN_OWN_EXERCISE']
            if ctl['phase']=='takeup':cs=cs+p.get('historically_possible_productive_vocal_takeups',[])
            if ctl['phase']=='exercise':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='SING' and q['basis']['project_ref']==ctl['pid']:
                        cs=cs+[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}];break
            return {'task':task,'candidates':cs}
        raise AssertionError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(str(db),semantic=svc)
    def child():return r.ledger.actor('nadia')[1]
    def world():return r.ledger.world()[1]
    try:
        others=[adult('father','Father'),adult('mother','Mother')]
        for a in others:a['projects']=[{'id':'speech:'+a['id'],'object':'ordinary vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}]
        w0=blank_world();w0['sites']['home']['ordinary_lived_course']='SOURCEFREE_ACTOR_ADDRESSED_PERIOD_R1';r.ledger.initialize(w0,[newborn('nadia','Nadia'),*others])
        T.assertEqual(r.step('nadia')['attempt'],'SIGNAL')
        ref=next(q['id'] for q in child()['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'))
        start=world()['clock'];src=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':start,'end_clock':start+180,'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref']
        r.background(180,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':src,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])
        ctl['other']='father';T.assertEqual(r.step('nadia')['coactor'],'SPEAK');r.background(14);ctl['other']='mother';T.assertEqual(r.step('nadia')['coactor'],'SPEAK');r.step('mother')
        ctl['phase']='own';T.assertEqual(r.step('nadia')['attempt'],'SING');T.assertEqual(len(child()['possible_ends']),1);T.assertFalse(child()['projects']);r.background(2)
        ctl['phase']='trial';T.assertEqual(r.step('nadia')['attempt'],'SING');ctl['phase']='takeup';T.assertEqual(r.step('nadia')['status'],'PERFORMED');proj,=child()['projects'];ctl.update(phase='exercise',pid=proj['id'])
        for i in range(3):T.assertEqual(r.step('nadia')['attempt'],'SING')
        a=child();s=world();routine,=[q for q in acquired_routine_processes(s) if q['actor']=='nadia'];T.assertEqual(routine['routine_project_ref'],proj['id'])
        anchor=a['power_exercises'][-1];T.assertIsNotNone(qualified_project_exercise_basis(a,proj['id'],anchor['id'],'SING','home',s['clock']))
        prior_periods=len(a['practice_exposures']); prior_public=copy.deepcopy(s['public_history']); start=s['clock'];period=None
        if mode=='explicit_anchor':
            ref=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':start,'end_clock':start+2,'max_hours_per_active_day':1,'description':'explicit anchored counterpart (same practice)','operation':'SING','practice_project_ref':proj['id'],'project_exercise_ref':anchor['id']})['source_ref']
            period=r.background(2,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':ref,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'operation':'SING','mode':'SOLO_COMPONENT_PRACTICE','practice_project_ref':proj['id'],'project_exercise_ref':anchor['id']}])['period']
        else:period=r.background(2,[],electing_actor_ids=['nadia'])['period']
        T.assertEqual(world()['public_history'],prior_public)
        body_after=copy.deepcopy(child()['body']); world_after=copy.deepcopy(world()); new=child()['practice_exposures'][prior_periods:];T.assertEqual(len(new),int(mode!='abstain'));T.assertEqual(bool(period['supported_practice_doses']),mode!='abstain')
        from um_sorok_organism.ordinary_life import actor_local_period_basis
        course=actor_local_period_basis(world(),child(),period['id']);T.assertEqual(course['qualified_personal_aggregate_receipt_refs'],[q['id'] for q in new])
        course_controls=[]
        if new:
            for field,value in [('location','foreign'),('supported_exposure_fraction',.5),('source_qualified_exposure_fraction',.5),('modeled_practice_hours',999.)]:
                cut=copy.deepcopy(child());next(q for q in cut['practice_exposures'] if q['id']==new[0]['id'])[field]=value;T.assertEqual(actor_local_period_basis(world(),cut,period['id'])['qualified_personal_aggregate_receipt_refs'],[]);course_controls.append(field)
            if mode=='native' and patched:
                cut=copy.deepcopy(child());next(q for q in cut['practice_exposures'] if q['id']==new[0]['id']).pop('modeled_practice_hours');T.assertEqual(actor_local_period_basis(world(),cut,period['id'])['qualified_personal_aggregate_receipt_refs'],[]);course_controls.append('missing anchored dose')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);T.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
        ctl['phase']='recover';T.assertEqual(r.step('nadia')['attempt'],'REST');T.assertEqual(r.step('nadia')['attempt'],'REST')
        ctl['phase']='receive'
        if forged:
            from um_sorok_organism.development import InvalidDevelopment
            old=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
            with T.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_AGGREGATE_PRACTICE_SOURCE'):r.step('nadia')
            T.assertEqual(old,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));return {'mode':mode,'forged_atomic_rollback':True}
        T.assertEqual(r.step('nadia')['attempt'],'SING');a=child();ep=a['lived_genesis_episodes'][-1];T.assertIsNotNone(_receiving_exercise(a,ep['event_ref'],ep['experience_ref']));T.assertTrue(r.verify()['valid'])
        qualifies=mode=='explicit_anchor' or (mode=='native' and patched);formed=qualifies and admit;T.assertEqual(bool(offers),qualifies);T.assertEqual('ordinary_play' in a['forms'],formed)
        from um_sorok_organism.historical_formation import historical_form_standing
        from um_sorok_organism.constitution import materialize,actor_access,compose
        cut_controls=[]
        if formed:
            f=a['forms']['ordinary_play'];T.assertTrue(historical_form_standing(a,f));basis=f['historical_formation']['aggregate_practice_basis'];T.assertEqual(basis['practice_ref'],new[0]['id'])
            for field,key in (('practice_exposures','practice_ref'),('power_exercises','anchor_ref'),('lived_genesis_episodes','receiving_episode_ref'),('lived_genesis_episodes','prior_episode_ref')):
                cut=copy.deepcopy(a);cut[field]=[q for q in cut[field] if q['id']!=basis[key]];T.assertFalse(historical_form_standing(cut,f))
                view=compose(materialize(cut,world()),actor_access(cut,world()));T.assertNotIn('ordinary_play',[q['id'] for q in view.recruited]);cut_controls.append(field+':'+key)
        if formed:
            from um_sorok_organism.mediated_efficacy import settled_aggregate_practice_witness
            w=world();ref=basis['practice_ref'];p=next(p for p in w['historical_periods'] if ref in p['qualified_aggregate_practice_refs']);src=new[0]['source_ref']
            T.assertIsNotNone(settled_aggregate_practice_witness(w,a,ref))
            T.assertIsNone(settled_aggregate_practice_witness(w,r.ledger.actor('mother')[1],ref))
            before_world=copy.deepcopy(w);before_actor=copy.deepcopy(a)
            for name in ('registry','period','allocation','reserve','dose','election') if mode=='native' else ('registry','period','allocation','reserve','dose'):
                z=copy.deepcopy(w)
                zp=next(p0 for p0 in z['historical_periods'] if p0['id']==p['id']);al=next(v for v in z['historical_time_allocations'] if v['id']==p['qualified_material_time_allocation_ref'])
                if name=='registry':z['routine_source_registry'].pop(src)
                elif name=='period':z['historical_periods'].remove(zp)
                elif name=='allocation':z['historical_time_allocations'].remove(al)
                elif name=='reserve':al['simultaneous_body_reserve_claims']=[]
                elif name=='dose':zp['supported_practice_doses'][0]['supported_hours']=0
                elif name=='election':next(q for q in zp['processes'] if q['source_ref']==src)['ordinary_own_course_election_basis']['days']+=1
                T.assertIsNone(settled_aggregate_practice_witness(z,a,ref),name)
                cv=materialize(a,z);T.assertNotIn(ref,cv.qualified_aggregate_practice_world_refs);T.assertFalse(historical_form_standing(cv,f));T.assertIn('ordinary_play',cv.forms)
                view=compose(cv,actor_access(a,z));T.assertNotIn('ordinary_play',[q['id'] for q in view.recruited]);cut_controls.append('world:'+name)
            T.assertEqual(w,before_world);T.assertEqual(a,before_actor)
        before=copy.deepcopy(a);snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);T.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
        ctl['phase']='intervening_wait';T.assertEqual(r.step('nadia')['attempt'],'WAIT');ctl['phase']='formed_later';later=r.step('nadia');T.assertEqual(later['attempt'],'SING' if (formed and recruitment_mode=='INHABITED_LOCAL_CONTEXT') or alternative_child else 'WAIT');T.assertEqual(later['status'],'PERFORMED');T.assertTrue(r.verify()['valid'])
        mother=r.ledger.actor('mother')[1];p=mother['projects'][0]
        expect_offer=later['attempt']=='SING'
        T.assertEqual(bool(mother_offers),expect_offer);T.assertEqual(bool(p.get('productive_witness_means')),expect_offer and mother_admit)
        if mother_offers:
            src=mother_offers[0]['productive_witness_basis'];T.assertEqual(src['counterpart_ref'],'nadia');T.assertNotIn('aggregate_practice_basis',str(src));T.assertNotIn('ordinary_play',str(src))
        maternal_controls=[]
        if p.get('productive_witness_means'):
            from um_sorok_organism.constitution import materialize,actor_access,compose
            b=p['productive_witness_means'];w=world()
            def get_options(actor):
                s=compose(materialize(actor,w),actor_access(actor,w));return [q for o in s.candidate_actions for q in o.get('practical_alternatives',[]) if q.get('project_id')=='speech:mother']
            initial=get_options(mother);T.assertTrue(any(q['operation']=='ORIENT' for q in initial));T.assertTrue(any(q['operation']=='SPEAK' for q in initial))
            for name in ('joint participation','joint episode','solo receipt','joint receipt','own actual course','own lived attempt','solo modality','solo context','admission history'):
                cut=copy.deepcopy(mother);cp=cut['projects'][0]
                if name=='joint participation':cut['participation_history']=[q for q in cut['participation_history'] if q['id']!=b['joint_participation_ref']]
                elif name=='joint episode':cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes'] if q['id']!=b['joint_episode_ref']]
                elif name=='solo receipt':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=b['solo_event_ref']]
                elif name=='joint receipt':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=b['joint_event_ref']]
                elif name=='own actual course':cp['operational_history']=[]
                elif name=='own lived attempt':cp['lived_attempt_history']=[]
                elif name=='solo modality':next(q for q in cut['evidence_paths'] if q['event']==b['solo_event_ref'])['received_sensory_modalities_analytic_only']['received_sign_modalities']=[]
                elif name=='solo context':next(q for q in cut['evidence_paths'] if q['event']==b['solo_event_ref']).pop('received_local_vocal_context')
                else:cp['productive_witness_history']=[]
                opts=get_options(cut);speak=any(q['operation']=='SPEAK' for q in opts);orient=any(q['operation']=='ORIENT' for q in opts);T.assertTrue(speak);T.assertEqual(orient,not source_patch);maternal_controls.append({'cut':name,'SPEAK':speak,'ORIENT':orient})
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);T.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
        ctl['phase']='mother_receive';m=r.step('mother');T.assertEqual(bool(mother_options),expect_offer and mother_admit);T.assertEqual(m['attempt'],'ORIENT' if expect_offer and mother_admit and mother_elect else 'WAIT');T.assertEqual(m['status'],'PERFORMED');T.assertTrue(r.verify()['valid'])
        child_now=child();w_now=world();has_new=formed and m['attempt']=='ORIENT' and child_reconstitute
        T.assertEqual('receptive_context' in child_now['forms'],has_new);T.assertEqual(bool(child_reconstitution),has_new)
        from um_sorok_organism.historical_formation import historical_form_standing
        from um_sorok_organism.constitution import materialize,actor_access,compose
        rec_controls=[]
        if has_new:
            f=child_now['forms']['receptive_context'];h=f['historical_formation'];T.assertEqual(f['enables'],[]);T.assertEqual(h['reconstitutive_current_witness']['kind'],'RECEIVED_OTHER_SIGN');T.assertTrue(historical_form_standing(child_now,f))
            opts=compose(materialize(child_now,w_now),actor_access(child_now,w_now));T.assertIn('ordinary_play',[z['id'] for z in opts.recruited]);T.assertIn('receptive_context',[z['id'] for z in opts.recruited]);T.assertFalse(any(z['kind']=='performed_sing' for z in opts.accessible_cues))
            for name in ('current other receipt','prior formation episode','aggregate dose','source form'):
                cut=copy.deepcopy(child_now)
                if name=='current other receipt':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=h['event']]
                elif name=='prior formation episode':cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes'] if q['id']!=h['prior_episodes'][0]['ref']]
                elif name=='aggregate dose':ref=cut['forms']['ordinary_play']['historical_formation']['aggregate_practice_basis']['practice_ref'];cut['practice_exposures']=[q for q in cut['practice_exposures'] if q['id']!=ref]
                else:cut['forms'].pop('ordinary_play')
                T.assertFalse(historical_form_standing(cut,f));s=compose(materialize(cut,w_now),actor_access(cut,w_now));T.assertNotIn('receptive_context',[q['id'] for q in s.recruited]);T.assertNotIn('ordinary_play',[q['id'] for q in s.recruited]);rec_controls.append(name)
        if has_new:
            z=copy.deepcopy(w_now);ref=child_now['forms']['ordinary_play']['historical_formation']['aggregate_practice_basis']['practice_ref'];src=next(q['source_ref'] for q in child_now['practice_exposures'] if q['id']==ref);z['routine_source_registry'].pop(src)
            view=materialize(child_now,z);T.assertFalse(historical_form_standing(view,f));T.assertFalse(historical_form_standing(view,view.forms['ordinary_play']));opts=compose(view,actor_access(child_now,z));T.assertNotIn('ordinary_play',[q['id'] for q in opts.recruited]);T.assertNotIn('receptive_context',[q['id'] for q in opts.recruited]);rec_controls.append('world registry severance')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);T.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
        ctl['phase']='child_after_mother' ;x=r.step('nadia');T.assertEqual(x['attempt'],'SING' if has_new else 'WAIT');T.assertEqual(x['status'],'PERFORMED');T.assertTrue(r.verify()['valid'])
        result={'child_reconstitute':child_reconstitute,'child_reconstituted':has_new,'recursive_controls':rec_controls,'child_after_mother':x['attempt'],'child_reconstitution':child_reconstitution,'child_recruit_options':child_recruit_options,'maternal_controls':maternal_controls,'mother_admit':mother_admit,'mother_elect':mother_elect,'alternative_child':alternative_child,'mother_offers':mother_offers,'mother_options':mother_options,'mother_attempt':m['attempt'],'mode':mode,'project':proj['id'],'anchor':anchor['id'],'source_registry_process':routine,'period_id':period['id'],'supported_doses':period['supported_practice_doses'],'new_practice_exposures':new,'later_episode':ep['id'],'later_event':ep['event_ref'],'later_experience':ep['experience_ref'],'cold_ledger_valid':True,'body_after_period':body_after,'world_after_period_sha256':__import__('hashlib').sha256(json.dumps(world_after,sort_keys=True).encode()).hexdigest(),'form_admitted':formed,'offer':offers,'form':a['forms'].get('ordinary_play'),'later_form_option':later_options,'later_attempt':later['attempt'],'source_cuts':cut_controls,'course':course,'course_controls':course_controls,'recruitment_mode':recruitment_mode,'producer_patched':patched}
        return result
    finally:r.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        out=[]
        arms=[(True,True,True,True),(True,True,True,False),(True,False,True,True),(True,True,False,True),(False,True,True,True)]
        for i,(child_form,mother_admit,mother_elect,child_reconstitute) in enumerate(arms):
            out.append(arm(Path(tmp)/str(i),'native',child_form,False,'SITUATED_SIGN',True,mother_admit,mother_elect,True,True,child_reconstitute))
        print(json.dumps(out,sort_keys=True,indent=2))
