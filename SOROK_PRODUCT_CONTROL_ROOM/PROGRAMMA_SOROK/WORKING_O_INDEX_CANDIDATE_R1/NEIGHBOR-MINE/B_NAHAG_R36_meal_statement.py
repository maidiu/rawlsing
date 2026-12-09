"""Actual C71 joined candidate: independent delivery, personally received report, later course."""
import json,tempfile,unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY,actor_local_period_basis
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.prospective_course_statement import notice_ref,received_course_history,statement_revision_standing
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do,offer
T=unittest.TestCase()
def arm(stock,mode):
    ctl={'phase':'train','offers':[],'report':None,'elections':[]}
    def model(task,p):
        if task=='prospective_course_election':
            selected=[q['option']['option_id'] for q in p['options'] if q['option']['operation']=='EAT' and q['scope']=='RELEASE']
            ctl['elections'].append(len(selected))
            return {'task':task,'selected_option_ids':[] if mode=='no_choice' else selected}
        if task=='actor_attempt':
            for q in p['practical_options']:
                if ctl['phase']=='inspect' and q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK':return {'task':task,'practical_option_id':q['option_id']}
                if ctl['phase']=='train' and q['operation']=='EAT' and q['project_id']=='own-meals' and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            for q in p.get('historically_possible_recurrent_routines',[]):
                if ctl['phase']=='train' and q['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
            if ctl['phase']=='inspect' and p['actor']['id']=='mother':
                for q in p.get('historically_possible_routine_revisions',[]):
                    b=q['basis'];statement=b.get('own_course_statement_basis')
                    if b['operation']!='EAT' or not statement:continue
                    ctl['offers'].append(deepcopy(b));row=statement['course'];d=row.get('own_material_delivery',{});ctl['report']=deepcopy(row)
                    if not d or d['consumed_food_units']>=d['requested_food_units'] or mode=='decline':continue
                    # Controlled, fallible interpretation: shorten this course after a received shortfall report.
                    return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE','basis':b,'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.},'interpretive_hypothesis':'Reconsider the time committed to this meal course.'}]}
            return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise AssertionError(task)
    with tempfile.TemporaryDirectory() as d:
        db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
        try:
            w,p=fixture();program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);desk=notice_ref('workshop');program.update(duration=40,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}],'statement_notice_ref':ref});w['sites']['workshop'].update(ordinary_lived_course=LIVED_COURSE_POLICY,prospective_course_statement_notice_ref=desk);w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']},{'id':desk,'location':'workshop','public':True,'origin_rule_ref':'workshop','public_text':'Own course statements.','public_terms':['own_course_inquiry']}];w['holdings']['mother']['food']=stock+3
            for a in p:
                if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
            r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
            for _ in range(3):T.assertEqual(r.step('mother')['attempt'],'EAT')
            ctl['phase']='quiet';meal,=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']=='QUALIFIED_SELF_MEAL'];rr=meal['source_ref'];start=r.ledger.world()[1]['clock'];rows=[]
            for a,h in [('mother',16),('neighbor',4)]:
                src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+30,'max_hours_per_active_day':h,'description':'qualified care'})
                rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
            r.background(2,rows);T.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
            active=[q for q in rows if q['actor']!='neighbor'] if mode=='no_support' else rows
            out=r.background(2,active,electing_actor_ids=['mother']);w=r.ledger.world()[1];a=r.ledger.actor('mother')[1];pid=out['period']['id'];T.assertEqual(actor_local_period_basis(w,a,pid)['qualified_personal_aggregate_receipt_refs'],[]);T.assertFalse(received_course_history(w,a,'workshop',rr));T.assertFalse(any('own_course_statement' in c for c in actor_access(a,w).cues))
            if mode=='no_inspect':T.assertEqual(do(r,'mother','WAIT')['status'],'PERFORMED')
            else:
                ctl['phase']='inspect';x=r.step('mother');ctl['phase']='quiet'
                if mode=='no_choice':T.assertNotEqual(x['status'],'PERFORMED')
                else:T.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
            a=r.ledger.actor('mother')[1];w=r.ledger.world()[1];received=received_course_history(w,a,'workshop',rr);routine=next(q for p in a['projects'] for q in p.get('recurrent_routines',[]) if q['id']==rr);revs=routine.get('revisions',[])
            positive=mode not in ('no_inspect','no_choice','no_support','decline') and stock<2
            T.assertEqual(bool(revs),positive);T.assertEqual(bool(received),mode not in ('no_inspect','no_choice'))
            if received:
                report=received[-1]['course'];T.assertEqual(report,ctl['report']);T.assertNotIn('withheld_family',report)
                if mode!='no_support':T.assertEqual(report['own_material_delivery'],{'requested_food_units':2.,'consumed_food_units':float(stock)})
                else:T.assertEqual(report['status'],'ELECTED_BUT_WITHHELD');T.assertNotIn('own_material_delivery',report)
                for key in ('participation_history','evidence_paths'):
                    bad=deepcopy(a);bad[key]=[];T.assertFalse(received_course_history(w,bad,'workshop',rr))
                bad=deepcopy(w);bad['cues']=[c for c in bad['cues'] if c['id']!=received[-1]['statement_cue_ref']];T.assertFalse(received_course_history(bad,a,'workshop',rr))
            if revs:
                T.assertTrue(statement_revision_standing(w,a,revs[0]));T.assertNotIn('recent_modeled_own_course_analytic_only',revs[0]['basis'])
                bad=deepcopy(a);bad['participation_history']=[];T.assertFalse(statement_revision_standing(w,bad,revs[0]))
            snap=(w,a);r.close();r=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((r.ledger.world()[1],r.ledger.actor('mother')[1]),snap)
            T.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');later=r.background(2,rows,electing_actor_ids=['mother']);a=r.ledger.actor('mother')[1];routine=next(q for p in a['projects'] for q in p.get('recurrent_routines',[]) if q['id']==rr);last=[q for q in routine.get('modeled_course_receipts',[]) if q['period_ref']==later['period']['id']];hours=last[0]['own_modeled_hours'] if last else 0.
            T.assertEqual(hours,0. if mode=='no_choice' else 1. if positive else 2.);T.assertTrue(r.verify()['valid']);return {'mode':mode,'stock':stock,'received':bool(received),'report':ctl['report'],'revised':bool(revs),'later_hours':hours}
        finally:r.close()
print(json.dumps([arm(stock,mode) for stock,mode in [(2,'full'),(1,'partial'),(0,'empty'),(0,'decline'),(0,'no_inspect'),(2,'no_support'),(2,'no_choice')]],sort_keys=True,indent=2))
