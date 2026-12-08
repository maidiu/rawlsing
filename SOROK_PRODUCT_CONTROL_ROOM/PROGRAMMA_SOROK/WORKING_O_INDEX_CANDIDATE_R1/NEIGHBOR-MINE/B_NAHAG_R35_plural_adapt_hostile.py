"""Focused hostile reader and actual runtime duplicate-nomination checks."""
import json,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import routine_exercises_on_path,acquired_routine_processes
T=unittest.TestCase();results=[]
for op in ('REST','EAT'):
    ctl={'double':True}
    def model(task,p):
        if task=='actor_attempt':
            if p['actor']['id']=='mother':return {'task':task,'action':op,'project_ids':['p','q']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
            rows=p.get('historically_possible_recurrent_routines',[])
            return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':row['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})} for row in (rows if ctl['double'] else rows[1:2])]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
        try:
            w=blank_world();w['holdings']={'mother':{'food':10}}
            a=adult('mother','Mother','workshop');b=adult('father','Father','workshop');n=newborn('nadia','Nadia','workshop')
            a['body']['rest']=.3;a['body']['nutrition']=.3
            a['projects']=[{'id':p,'object':p,'means':[op],'status':'active'} for p in ('p','q')]
            r.ledger.initialize(w,[a,b,n]);r.step('mother');r.step('mother');snap=(r.ledger.world(),r.ledger.actor('mother'),r.ledger.events());a=snap[1][1];path=a['evidence_paths'][-1]
            T.assertEqual(len(routine_exercises_on_path(a,path)),2)
            mutants={}
            for kind in ('missing_projection','unselected_project','changed_option','changed_episode_set','lost_project_history','lost_lived_attempt','wrong_food_origin','wrong_clock'):
                aa=deepcopy(a);pp=aa['evidence_paths'][-1];rr=pp['routine_exercise_projections_analytic_only']
                if kind=='missing_projection':rr.pop()
                if kind=='unselected_project':rr[0]['project_ref']='alien'
                if kind=='changed_option':rr[0]['practical_option_ref']='forged'
                if kind=='changed_episode_set':aa['lived_genesis_episodes'][-1]['selected_project_refs']=['p']
                if kind=='lost_project_history':aa['projects'][1]['operational_history'].pop()
                if kind=='lost_lived_attempt':aa['projects'][1]['lived_attempt_history'].pop()
                if kind=='wrong_food_origin':rr[0]['food_origin']='FORGED'
                if kind=='wrong_clock':rr[0]['clock']+=1
                T.assertEqual(routine_exercises_on_path(aa,pp),[],kind);mutants[kind]='REFUSED'
            try:r.step('mother')
            except ValueError as e:err=str(e)
            else:raise AssertionError('duplicate nomination accepted')
            T.assertEqual((r.ledger.world(),r.ledger.actor('mother'),r.ledger.events()),snap);T.assertTrue(r.verify()['valid']);T.assertEqual(acquired_routine_processes(r.ledger.world()[1]),[])
            ctl['double']=False;x=r.step('mother');T.assertEqual(x['status'],'PERFORMED');ps=acquired_routine_processes(r.ledger.world()[1]);T.assertEqual(len(ps),1);T.assertEqual(ps[0]['routine_project_ref'],'q')
            T.assertTrue(r.verify()['valid']);results.append({'op':op,'mutants':mutants,'duplicate':err,'rollback':True,'one_selected':'q'})
        finally:r.close()
print(json.dumps(results,sort_keys=True,indent=2))
