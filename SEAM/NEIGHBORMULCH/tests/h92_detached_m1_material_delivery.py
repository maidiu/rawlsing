"""Released care time supports purchases and meals without retroactive food or cash."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class DetachedMaterialDeliveryStatement(unittest.TestCase):
    def test_allocated_time_not_material_delivery(self):
        from um_sorok_organism.dependent_care import care_time_notice_ref
        from um_sorok_organism.prospective_course_statement import notice_ref,own_course_rows
        from um_sorok_organism.constitution import actor_access
        choice={'op':'BUY_FOOD'}
        def model(task,p):
            if task=='prospective_course_election':
                return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if q['scope']=='RELEASE']}
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']==choice['op'] and q['project_id']==('shopping' if choice['op']=='BUY_FOOD' else 'own-meals') and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation'] in ('EAT','BUY_FOOD'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode,opening,stock in [('full',.5,2),('reverse',.5,2),('cash_short',0.,2),('stock_short',.5,1),('no_support',.5,2)]:
                choice['op']='BUY_FOOD';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=30,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=0.;w['accounts']['mother']=.75+opening;w['sites']['workshop']['food']=stock+3
                    program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program['supplemental_guardian_care']['statement_notice_ref']=ref
                    desk=notice_ref('workshop');w['sites']['workshop']['prospective_course_statement_notice_ref']=desk
                    w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']},{'id':desk,'location':'workshop','public':True,'origin_rule_ref':'workshop','public_text':'Own course statements.','public_terms':['own_course_inquiry']}]
                    for a in p:
                        if a['id']=='mother':a['projects'] += [{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'BUY_FOOD')
                    choice['op']='EAT'
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'EAT')
                    acquired={q['kind']:q for q in acquired_routine_processes(r.ledger.world()[1])};self.assertEqual(set(acquired),{'QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE'});self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],0.)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4)]:
                        src=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified continuing course'})
                        q={'kind':kind,'actor':a,'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                        else:q['contingent_on_guardian_release']=True
                        rows.append(q)
                    r.background(2,rows);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
                    if mode=='no_support':rows=[q for q in rows if q['actor']!='neighbor']
                    from um_sorok_organism.prospective_course_selection import prospective_course_packet
                    packet=prospective_course_packet(r.ledger.world()[1],r.ledger.actor('mother')[1],2)
                    self.assertEqual({q['option']['operation'] for q in packet['options']},{'BUY_FOOD','EAT'})
                    out=r.background(2,list(reversed(rows)) if mode=='reverse' else rows,electing_actor_ids=['mother']);w=r.ledger.world()[1]
                    before=deepcopy(w['public_history']);self.assertFalse(any('own_course_statement' in c for c in actor_access(r.ledger.actor('mother')[1],w).cues))
                    records=own_course_rows(w,'mother','workshop',w['clock']);self.assertEqual(len(records),2)
                    result=do(r,'mother','INSPECT',obj=desk);self.assertEqual(result['status'],'PERFORMED');w=r.ledger.world()[1]
                    cue,=[c for c in actor_access(r.ledger.actor('mother')[1],w).cues if 'own_course_statement' in c]
                    self.assertEqual(cue['own_course_statement']['courses'],records)
                    by_op={x['operation']:x for x in records}
                    if mode=='no_support':self.assertTrue(all(q['status']=='ELECTED_BUT_WITHHELD' and 'own_material_delivery' not in q for q in records))
                    else:
                        self.assertTrue(all(q['status']=='ELECTED_AND_ALLOCATED' and q['allocated_modeled_hours']==2. for q in records))
                        self.assertEqual(by_op['EAT']['own_material_delivery'],{'requested_food_units':2.,'consumed_food_units':0.})
                        amount=0. if mode=='cash_short' else float(stock)
                        self.assertEqual(by_op['BUY_FOOD']['own_material_delivery'],{'requested_food_units':2.,'purchased_food_units':amount,'actual_paid_model':amount*.25})
                        self.assertNotIn('opening_cash',str(records));self.assertNotIn('remaining_stock',str(records))
                        bad=deepcopy(w);bad['material_purchase_periods'][-1]['purchased_food_units']=99.
                        with self.assertRaises(ValueError):own_course_rows(bad,'mother','workshop',bad['clock'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
