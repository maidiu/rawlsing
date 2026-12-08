import json,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.historical_routine_reorganization import method_standing
from test_h42_m2_dependent_care import fixture,do,offer
T=unittest.TestCase()
def arm(stock,mode):
    ctl={'op':'REST','phase':'acquire','offers':[],'packets':[],'applications':[]}
    projects={'REST':'recovery','EAT':'own-meals','BUY_FOOD':'shopping'}
    def model(task,p):
        if task=='actor_attempt':
            for q in p['practical_options']:
                if q['operation']==ctl['op'] and q['project_id']==projects[ctl['op']] and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):
                    return {'task':task,'practical_option_id':q['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            cs=[]
            if ctl['phase']=='acquire':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    op=q['basis']['operation']
                    if op in ('EAT','REST'):
                        c={'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                        if op=='EAT':c['food_units_per_active_day']=1.
                        cs.append(c);break
            if ctl['phase']=='revise':
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']=='REST':
                        cs.append({'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.},'interpretive_hypothesis':'Make space for other ordinary commitments.'});break
            if ctl['phase']=='form' and p['actor']['id']=='mother':
                offers=p.get('historically_possible_regulatory_methods',[]);ctl['offers']=deepcopy(offers);ctl['packets']=deepcopy(p)
                if offers and mode!='abstain':
                    q=offers[0];cs.append({'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],'future_operation':'REST','recruitment_polarity':'APPROACH','method_meaning':'Make room to reconsider commitments.'})
            if ctl['phase']=='use' and p['actor']['id']=='mother':
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']=='EAT':
                        methods=q.get('historically_available_regulatory_methods',[]);ctl['applications']=deepcopy(methods)
                        if methods:cs.append({'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.},'regulatory_method_ref':methods[0]['method_ref']})
                        break
            return {'task':task,'candidates':cs}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
        try:
            w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=50,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=stock+3;w['accounts']['mother']=2.;w['sites']['workshop']['food']=10
            for a in p:
                if a['id']=='mother':a['projects'] += [{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'recovery','object':'bodily recovery','means':['REST'],'status':'active'}]
                if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
            r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
            for op in ('REST','EAT'):
                ctl.update(op=op,phase='acquire')
                for _ in range(3):T.assertEqual(r.step('mother')['attempt'],op)
            ctl.update(op='REST',phase='revise');T.assertEqual(r.step('mother')['attempt'],'REST');ctl['phase']='quiet'
            actor=r.ledger.actor('mother')[1];rr=next(q for p in actor['projects'] if p['id']=='recovery' for q in p['recurrent_routines']);T.assertEqual(rr['revisions'][-1]['mode'],'RESIZE')
            meal,=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']=='QUALIFIED_SELF_MEAL'];T.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],stock)
            start=r.ledger.world()[1]['clock'];rows=[]
            for a,h in [('mother',16),('neighbor',4)]:
                src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                if a=='neighbor' and mode=='no_support':continue
                rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
            if mode!='no_choice':rows.append({**meal,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
            r.background(2,rows);w=r.ledger.world()[1];effect=w.get('material_self_meal_periods',[]);actor=r.ledger.actor('mother')[1];receipt=next(q for p in actor['projects'] if p['id']=='own-meals' for q in p['recurrent_routines']).get('modeled_course_receipts',[])
            ctl.update(op='BUY_FOOD',phase='quiet');x=r.step('mother');T.assertEqual(x['attempt'],'BUY_FOOD');T.assertEqual(x['status'],'PERFORMED')
            ctl.update(op='EAT',phase='form');x=r.step('mother');T.assertEqual(x['attempt'],'EAT');T.assertEqual(x['status'],'PERFORMED')
            actor=r.ledger.actor('mother')[1];forms=[q for q in actor['forms'].values() if q.get('routine_reorganization_basis')];standing=[method_standing(actor,q) for q in forms]
            T.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual(r.ledger.actor('mother')[1],actor);T.assertTrue(r.verify()['valid'])
            ctl.update(op='REST',phase='use');x=r.step('mother');T.assertEqual(x['attempt'],'REST');T.assertEqual(x['status'],'PERFORMED')
            actor=r.ledger.actor('mother')[1];newrev=next(q for p in actor['projects'] if p['id']=='own-meals' for q in p['recurrent_routines']).get('revisions',[])
            T.assertEqual(bool(newrev),bool(forms));T.assertTrue(r.verify()['valid'])
            ctl.update(op='BUY_FOOD',phase='quiet')
            for _ in range(2):
                x=r.step('mother');T.assertEqual(x['attempt'],'BUY_FOOD');T.assertEqual(x['status'],'PERFORMED')
            after=r.background(2,rows)['period'];actor=r.ledger.actor('mother')[1];last=next(q for p in actor['projects'] if p['id']=='own-meals' for q in p['recurrent_routines']).get('modeled_course_receipts',[])
            T.assertTrue(r.verify()['valid']);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual(r.ledger.actor('mother')[1],actor);T.assertTrue(r.verify()['valid'])
            return {'later_course':last[-1] if last and last[-1]['period_ref']==after['id'] else None,'applications':ctl['applications'],'new_revision':newrev,'stock':stock,'mode':mode,'meal_consumption':effect[0]['consumed_food_units'] if effect else None,'course':receipt,'offers':ctl['offers'],'forms':[{'id':q['id'],'basis':q['routine_reorganization_basis'],'content':q['content']} for q in forms],'standing':standing,'packet_keys':sorted(ctl['packets'])}
        finally:r.close()
results=[arm(stock,mode) for stock,mode in [(2,'full'),(1,'partial'),(0,'empty'),(0,'abstain'),(2,'no_support'),(2,'no_choice')]]
for row in results:
    expected=row['mode'] in ('full','partial','empty')
    T.assertEqual(bool(row['forms']),expected)
    T.assertEqual(bool(row['new_revision']),expected)
    T.assertEqual(bool(row['offers']),row['mode'] not in ('no_support','no_choice'))
    if expected:T.assertEqual(row['later_course']['own_modeled_hours'],1.)
T.assertEqual(results[3]['later_course']['own_modeled_hours'],2.)
print(json.dumps(results,sort_keys=True,indent=2))
