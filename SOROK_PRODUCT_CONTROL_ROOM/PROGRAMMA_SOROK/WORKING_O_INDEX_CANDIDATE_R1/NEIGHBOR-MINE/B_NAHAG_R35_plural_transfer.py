"""Actual acquired REST/EAT method from workshop to independently exercised home."""
import json,tempfile,unittest,sys
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_routine_reorganization import method_standing,cross_setting_method_basis,available_methods
T=unittest.TestCase()
def arm(mode,repaired):
    ctl={'site':'workshop','op':'REST','phase':'acquire','offers':[],'basis':None,'method':None}
    def model(task,p):
        if task=='actor_attempt':
            op=ctl['op'];site=ctl['site'];pid=site+'-'+op
            if ctl['phase']=='transfer':
                refs={'plural':[pid,'care-capacity'],'reverse':['care-capacity',pid],'other':['care-capacity']}.get(mode)
                if refs:return {'task':task,'action':op,'project_ids':refs}
            opts=[q for q in p['practical_options'] if q['operation']==op and q['project_id']==pid and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD')]
            if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if ctl['phase']=='acquire':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    op=q['basis']['operation'];pid=ctl['site']+'-'+op
                    if op in ('EAT','REST') and q['basis']['project_ref']==pid:
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':12 if ctl['site']=='workshop' else 90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})}]}
            if ctl['phase'] in ('revise','use','transfer'):
                target={'revise':'REST','use':'EAT','transfer':'REST'}[ctl['phase']]
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']!=target:continue
                    methods=q.get('historically_available_regulatory_methods',[])
                    if ctl['phase']=='transfer':ctl.update(offers=deepcopy(methods),basis=deepcopy(q['basis']))
                    if ctl['phase']!='revise' and not methods:break
                    if ctl['phase']=='transfer' and mode=='abstain':break
                    c={'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if target=='EAT' else {})}}
                    if ctl['phase']=='revise':c['interpretive_hypothesis']='Make space for other commitments.'
                    else:c['regulatory_method_ref']=methods[0]['method_ref']
                    return {'task':task,'candidates':[c]}
            if ctl['phase']=='form':
                rows=p.get('historically_possible_regulatory_methods',[])
                T.assertEqual(len(rows),1);q=rows[0]
                return {'task':task,'candidates':[{'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],'future_operation':'REST','recruitment_polarity':'APPROACH','method_meaning':'Make room to reconsider commitments.'}]}
            return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
        def a():return r.ledger.actor('mother')[1]
        def w():return r.ledger.world()[1]
        def routine(site,op):
            rows=[q for p in a()['projects'] for q in p.get('recurrent_routines',[]) if q['location']==site and q['operation']==op];T.assertEqual(len(rows),1);return rows[0]
        def step(op,phase):
            ctl.update(op=op,phase=phase);x=r.step('mother');T.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'))
        def period(op):
            q,=[q for q in acquired_routine_processes(w()) if q['location']==ctl['site'] and q['source_ref']==routine(ctl['site'],op)['id']];return r.background(2,[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}])['period']
        try:
            world=blank_world();world['holdings']={'mother':{'food':40}};world['sites']['home']['shared_household_food']=False;world['sites']['home']['food']=0
            mother=adult('mother','Mother','workshop');mother['projects']=[{'id':site+'-'+op,'object':site+' '+op,'means':[op],'status':'active'} for site in ('workshop','home') for op in ('REST','EAT')]+[{'id':'care-capacity','object':'remain capable of care','means':['EAT'],'status':'active'}]
            r.ledger.initialize(world,[mother]);
            for op in ('REST','EAT'):
                for _ in range(3):step(op,'acquire')
            step('REST','revise');period('EAT');step('EAT','form');f,=[q for q in a()['forms'].values() if q.get('routine_reorganization_basis')];T.assertTrue(method_standing(a(),f));ctl['method']=f['id'];step('REST','use');T.assertEqual(routine('workshop','EAT')['revisions'][-1]['regulatory_method_ref'],f['id'])
            if mode!='no_origin':period('EAT')
            expiry=max(routine('workshop',op)['through_clock'] for op in ('REST','EAT'))
            r.background(expiry-w()['clock']+1,[]);T.assertTrue(method_standing(a(),f));ctl['phase']='quiet';T.assertEqual(r.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED');ctl['site']='home'
            for op in ('REST','EAT'):
                for _ in range(3):step(op,'acquire')
            if mode!='no_local':period('EAT')
            snap=(w(),a());r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((w(),a()),snap)
            step('EAT','transfer');actor=a();f2=actor['forms'][f['id']];T.assertEqual(f,f2);T.assertTrue(method_standing(actor,f2));basis=ctl['basis'];transfer=cross_setting_method_basis(actor,f2,basis)
            offered=mode in ('single','abstain') or (repaired and mode in ('plural','reverse'))
            T.assertEqual(bool(ctl['offers']),offered);T.assertEqual(bool(transfer),offered)
            new=bool(routine('home','REST').get('revisions'));T.assertEqual(new,offered and mode!='abstain')
            if transfer:
                T.assertEqual((transfer['origin_location'],transfer['location']),('workshop','home'))
                if mode in ('plural','reverse'):
                    bad=deepcopy(actor);path=next(p for p in bad['evidence_paths'] if p['event']==basis['event_ref']);path['routine_exercise_projections_analytic_only'].pop()
                    T.assertTrue(method_standing(bad,f2));T.assertIsNone(cross_setting_method_basis(bad,f2,basis));T.assertFalse(available_methods(bad,basis))
                for side in ('origin','local'):
                    bad=deepcopy(actor);rr=next(q for p in bad['projects'] for q in p.get('recurrent_routines',[]) if q['id']==transfer[side+'_routine_ref']);rr['modeled_course_receipts']=[q for q in rr['modeled_course_receipts'] if q['period_ref']!=transfer[side+'_period_ref']]
                    T.assertIsNone(cross_setting_method_basis(bad,f2,basis));T.assertFalse(available_methods(bad,basis))
            snap=(w(),a());r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((w(),a()),snap);last=period('REST');q=routine('home','REST')['modeled_course_receipts'][-1];T.assertEqual(q['period_ref'],last['id']);T.assertEqual(q['own_modeled_hours'],1. if new else 2.);T.assertTrue(r.verify()['valid'])
            return {'mode':mode,'offer':offered,'revision':new,'later_hours':q['own_modeled_hours'],'transfer':bool(transfer),'same_method':f==f2}
        finally:r.close()
print(json.dumps([arm(mode,sys.argv[1]=='repaired') for mode in ('single','plural','reverse','other','no_origin','no_local','abstain')],sort_keys=True,indent=2))
