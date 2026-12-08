"""C401 unmodified runtime: joint selection vs acquired recurrent course."""
import json,tempfile,unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes,REST_RECOVERY_KIND
T=unittest.TestCase()
def arm(mode,op='REST'):
    selected=[];offers=[];states=[];turn=0
    schedule={'single':[('p',)]*3,'plural':[('p','q')]*3,'reverse':[('q','p')]*3,'mixed':[('p',),('p','q'),('p',)],'alternate':[('p',),('q',),('p',)],'abstain':[('p',)]*3,'none':[()]*3}[mode]
    def model(task,p):
        if task=='actor_attempt':
            if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
            refs=schedule[turn]; selected.append(list(refs));return {'task':task,'action':op,**({'project_ids':list(refs)} if refs else {})}
        if task=='development':
            if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
            rows=p.get('historically_possible_recurrent_routines',[]);offers.append(rows)
            if rows and mode!='abstain':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})}]}
            return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=100.;w['holdings']={'mother':{'food':10}}
            a=adult('mother','Mother','workshop');b=adult('father','Father','workshop');n=newborn('nadia','Nadia','workshop');a['body']['rest']=.3;a['body']['nutrition']=.3
            a['projects']=[{'id':'p','object':'ordinary bodily recuperation' if op=='REST' else 'own nourishment','means':[op],'status':'active'},{'id':'q','object':'remaining able to care for child','means':[op],'status':'active'}]
            r.ledger.initialize(w,[a,b,n]);
            for turn in range(3):
                x=r.step('mother');T.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'));act=r.ledger.actor('mother')[1]
                states.append({'body':act['body'],'path':act['evidence_paths'][-1],'histories':[{'id':p['id'],'ops':p.get('operational_history',[])} for p in act['projects']]})
            a=r.ledger.actor('mother')[1];w=r.ledger.world()[1];T.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual(r.ledger.actor('mother')[1],a);T.assertTrue(r.verify()['valid']);
            procs=acquired_routine_processes(w)
            # Each mode has identical actual focal operations. Only single selected course
            # should currently offer a period routine; never synthesize one for plural.
            T.assertEqual(bool(procs),mode=='single');T.assertEqual(bool(any(offers)),mode in ('single','abstain'))
            days=2
            period=r.background(days,[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in procs])['period'];after=r.ledger.actor('mother')[1];ww=r.ledger.world()[1];T.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual(r.ledger.actor('mother')[1],after);T.assertTrue(r.verify()['valid'])
            return {'mode':mode,'operation':op,'selected':selected,'offers':[len(x) for x in offers],'focal_bodies':[x['body'] for x in states],'focal_refs':[x['path'].get('selected_project_refs') for x in states],'exercises':[x['path'].get('routine_exercise_analytic_only') for x in states],'history':states[-1]['histories'],'routine_processes':procs,'post_body':after['body'],'rest_effects':ww['historical_time_allocations'][-1].get('rest_recovery_periods',[]),'meal_effects':ww.get('material_self_meal_periods',[]),'period':period['id']}
        finally:r.close()
results=[]
for op in ['REST','EAT']:
    for mode in ['single','plural','reverse','mixed','alternate','abstain','none']:
        results.append(arm(mode,op))
    a=results[-7:];T.assertTrue(all(x['focal_bodies']==a[0]['focal_bodies'] for x in a))
print(json.dumps(results,sort_keys=True,indent=2))
