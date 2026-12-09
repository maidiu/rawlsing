"""Continue exact R36 statement court into acquired regulation, then actual later recovery."""
import hashlib,sys,json
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='96981c76a5e36b364717d768f928ee6f26b14cb42f6ce62f875f479a91724882':raise ValueError('BASE_SCRIPT')
s=raw.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:90])
 s=s.replace(old,new)
rep("ctl={'phase':'train','offers':[],'report':None,'elections':[]}","ctl={'phase':'train','offers':[],'report':None,'elections':[],'methods':[],'uses':[]}")
rep("                if ctl['phase']=='train' and q['operation']=='EAT'", "                if ctl['phase'] in ('rest_train','form','use') and q['operation']=='REST' and q['project_id']=='recovery':return {'task':task,'practical_option_id':q['option_id']}\n                if ctl['phase']=='train' and q['operation']=='EAT'")
rep("            if ctl['phase']=='inspect' and p['actor']['id']=='mother':", """            if ctl['phase']=='rest_train':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='REST':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
            if ctl['phase']=='form' and p['actor']['id']=='mother':
                ctl['methods']=deepcopy(p.get('historically_possible_regulatory_methods',[]))
                if ctl['methods'] and mode!='decline_method':
                    q=ctl['methods'][0];return {'task':task,'candidates':[{'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],'future_operation':'REST','recruitment_polarity':'APPROACH','method_meaning':'Reconsider how my time is used.'}]}
            if ctl['phase']=='use' and p['actor']['id']=='mother':
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']=='REST':
                        ctl['uses']=deepcopy(q.get('historically_available_regulatory_methods',[]))
                        if ctl['uses']:return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.},'regulatory_method_ref':ctl['uses'][0]['method_ref']}]}
            if ctl['phase']=='inspect' and p['actor']['id']=='mother':""")
rep("if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})", "if a['id']=='mother':a['projects'] += [{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'recovery','object':'recover bodily capacity','means':['REST'],'status':'active'}]")
rep("            for _ in range(3):T.assertEqual(r.step('mother')['attempt'],'EAT')", "            ctl['phase']='rest_train'\n            for _ in range(3):T.assertEqual(r.step('mother')['attempt'],'REST')\n            ctl['phase']='train'\n            for _ in range(3):T.assertEqual(r.step('mother')['attempt'],'EAT')")
# Add continuing trajectory before final return, keep the established first statement/revision and second election assertions.
rep("T.assertTrue(r.verify()['valid']);return {'mode':mode,'stock':stock,'received':bool(received),'report':ctl['report'],'revised':bool(revs),'later_hours':hours}", """T.assertTrue(r.verify()['valid'])
            rest=next(q for q in acquired_routine_processes(r.ledger.world()[1]) if q.get('kind')=='QUALIFIED_REST_RECOVERY');rp={**rest,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
            if mode!='no_local':r.background(2,[rp])
            ctl['phase']='form';x=r.step('mother');T.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'));ctl['phase']='quiet'
            a=r.ledger.actor('mother')[1];w=r.ledger.world()[1];forms=[f for f in a['forms'].values() if f.get('routine_reorganization_basis')]
            if revs:
                prior=revs[0];T.assertEqual(prior['basis']['own_attempt']['operation'],'INSPECT');T.assertEqual(prior['basis']['own_attempt']['selected_project_refs'],[]);T.assertTrue(statement_revision_standing(w,a,prior))
            expected_offer=repaired and positive and mode!='no_local'
            T.assertEqual(bool(ctl['methods']),expected_offer);expected=expected_offer and mode!='decline_method';T.assertEqual(bool(forms),expected)
            if forms:
                from um_sorok_organism.historical_routine_reorganization import method_standing,method_world_standing,possible_regulatory_methods,qualify_method
                form=forms[0];T.assertTrue(method_standing(a,form));T.assertTrue(method_world_standing(w,a,form))
                e=r.ledger.latest_event()['envelope']['payload']['private_actor_experience_receipts']['mother'];event=form['routine_reorganization_basis']['current_event_ref'];source=revs[0]['basis']['own_course_statement_basis']
                detached=deepcopy(a);del detached['forms'][form['id']];T.assertEqual(possible_regulatory_methods(detached,e,event,world=w),ctl['methods']);T.assertEqual(possible_regulatory_methods(detached,e,event),[])
                offer0=ctl['methods'][0];proposal={'routine_reorganization_basis_ref':offer0['basis_ref'],'historical_source_ref':offer0['historical_source_ref'],'perceived_cue_ref':offer0['perceived_cue_ref'],'future_operation':'REST','method_meaning':'Reconsider how my time is used.'}
                T.assertEqual(qualify_method(detached,e,event,proposal,world=w),form['routine_reorganization_basis'])
                for mutation in ('missing_statement_cue','missing_world_occurrence','missing_world_revision','forged_delivery','missing_actor_participation','missing_actor_path'):
                    z=deepcopy(w);b=deepcopy(a)
                    if mutation=='missing_statement_cue':z['cues']=[q for q in z['cues'] if q['id']!=source['statement_cue_ref']]
                    if mutation=='missing_world_occurrence':z['public_history']=[q for q in z['public_history'] if q.get('primary_occurrence_cue_ref')!=source['statement_cue_ref']]
                    if mutation=='missing_world_revision':z['routine_source_registry'][rr]['revisions']=[]
                    if mutation=='forged_delivery':next(q for q in z['material_self_meal_periods'] if q['source_ref']==rr)['consumed_food_units']=99.
                    if mutation=='missing_actor_participation':b['participation_history']=[q for q in b['participation_history'] if q['id']!=source['statement_participation_ref']]
                    if mutation=='missing_actor_path':b['evidence_paths']=[q for q in b['evidence_paths'] if q['event']!=source['statement_event_ref']]
                    T.assertFalse(method_world_standing(z,b,form),mutation)
                    del b['forms'][form['id']];T.assertEqual(possible_regulatory_methods(b,e,event,world=z),[],mutation)
                    with T.assertRaisesRegex(ValueError,'REGULATORY_METHOD_UNQUALIFIED_HISTORY'):qualify_method(b,e,event,proposal,world=z)
            snap=(w,a);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((r.ledger.world()[1],r.ledger.actor('mother')[1]),snap)
            ctl['phase']='use';x=r.step('mother');T.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'));ctl['phase']='quiet'
            a=r.ledger.actor('mother')[1];rest_row=next(q for p in a['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='REST');T.assertEqual(bool(rest_row.get('revisions')),expected)
            result=r.background(2,[rp]);a=r.ledger.actor('mother')[1];rest_row=next(q for p in a['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='REST');last=rest_row['modeled_course_receipts'][-1];T.assertEqual(last['period_ref'],result['period']['id']);T.assertEqual(last['own_modeled_hours'],1. if expected else 2.);T.assertTrue(r.verify()['valid'])
            return {'mode':mode,'stock':stock,'statement_revision':bool(revs),'reported':bool(received),'method_offer':bool(ctl['methods']),'formed':bool(forms),'later_recovery_hours':last['own_modeled_hours']}""")
start=s.index('print(json.dumps([arm(stock,mode)')
s=s[:start]
ns={'__name__':'statement_afterlife','repaired':sys.argv[2]=='repaired'};exec(compile(s,'<derived_statement_afterlife>','exec'),ns)
rows=[ns['arm'](stock,mode) for stock,mode in [(2,'full'),(1,'partial'),(0,'empty'),(0,'decline'),(0,'no_inspect'),(0,'decline_method'),(0,'no_local')]]
print(json.dumps(rows,sort_keys=True,indent=2))
