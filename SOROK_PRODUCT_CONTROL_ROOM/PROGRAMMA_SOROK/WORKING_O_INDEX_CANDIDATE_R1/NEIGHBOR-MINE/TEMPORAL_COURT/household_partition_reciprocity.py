"""Isolated temporal court: R102 actual material-to-affect continuation, varied committed settlement partitions.
R101 base: actual repeated purchases, optional routine,
independent production, scarce stock, cross-site provisioning and child nutrition.
Exact owner H37 fixture and wage source; no owner edits or authored receipts.
"""
import hashlib,json,unittest,tempfile,sys
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from test_h37_m2_food_production_household import household,wage_source
p=Path('tests/test_h37_m2_food_production_household.py')
b=p.read_bytes()
if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!='d5a35b553c3ae63058536c4aa660f473ec736984':raise ValueError('SOURCE_PIN')
class ContinuingHousehold(unittest.TestCase):
    def arm(self,db,acquire,inputs,orientation,partitions):
        ctl={'phase':'buy','received_offers':[],'call_offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor'):
                    return {'task':task,'action':'CARE' if ctl['phase']=='call' and p['actor']['id']=='mother' else 'REFUSE'}
                if p['actor']['id']=='nadia' and ctl['phase']=='call':
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request'].get('addressed_party_ref')=='mother']
                    self.assertEqual(len(rows),1)
                    ann=rows[0].get('particular_care_affective_currents_analytic_only',{});ctl['annotation']=deepcopy(ann)
                    if ann.get('status')=='APPROACH':return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                if ctl['phase']=='buy':
                    rows=[q for q in p['practical_options'] if q.get('operation')=='BUY_FOOD' and q.get('project_id')=='shopping']
                elif ctl['phase'] in ('feed','final_feed'):
                    rows=[q for q in p['practical_options'] if q.get('operation')=='FEED' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='nadia']
                    rows=sorted(rows,key=lambda q:q.get('selected_feeding_source')!='GIVER_HELD_FOOD')
                else:rows=[]
                if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if p['actor']['id']=='nadia':
                offers=p.get('historically_possible_lived_affects',[])
                if ctl['phase']=='final_feed' and p['experience'].get('own_action')=='RECEIVED_FEEDING':
                    rows=[q for q in offers if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual(len(rows),1);ctl['received_offers']=deepcopy(rows)
                    if orientation=='DECLINE':return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'materially received nourishment','personal_sense':'Bodily significance of this actual feeding relation.','course_orientation':orientation}]}
                if ctl['phase']=='orient':
                    from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
                    return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                if ctl['phase']=='call':
                    rows=[q for q in offers if q['source_kind']=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT']
                    ctl['call_offers']=deepcopy(rows)
                    if rows:
                        self.assertEqual(len(rows),1)
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'newly answered call','personal_sense':'This actual further response acquires a significance of its own.','course_orientation':'WITHHOLD'}]}
                return {'task':task,'candidates':[]}
            if acquire and ctl['phase']=='buy' and p['actor']['id']=='mother':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='BUY_FOOD':
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],
                          'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def open_rt():return ConstitutiveRuntime(str(db),semantic=svc)
        r=open_rt()
        def w():return r.ledger.world()[1]
        def held():return w().get('holdings',{}).get('mother',{}).get('food',0)
        def nutrition():return r.ledger.actor('nadia')[1]['body']['nutrition']
        def action(a,op,status='PERFORMED',**kw):
            x=r.step(a,requested_action=op,**kw)
            self.assertEqual((x['attempt'],x['status']),(op,status),x)
        try:
            world,people=household(inputs=inputs,initial_food=3)
            world['accounts']['mother']=2.
            r.ledger.initialize(world,people)
            for _ in range(3):
                x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('BUY_FOOD','PERFORMED'))
            self.assertEqual(held(),3);self.assertEqual(w()['sites']['workshop']['food'],0)
            self.assertEqual(len(acquired_routine_processes(w())),int(acquire))
            ctl['phase']='quiet'
            action('mother','REST');action('mother','MOVE',object_ref='home')
            ctl['phase']='feed'
            for _ in range(3):
                x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('FEED','PERFORMED'))
                action('mother','REST')
            self.assertEqual(held(),0)
            self.assertEqual(len(w()['material_feeding_events']),3)
            ctl['phase']='quiet';action('mother','MOVE',object_ref='workshop')
            start=w()['clock'];end=start+10
            workers=[wage_source(r,a,start,end,4) for a in ('father','neighbor')]
            ps=[{**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for p in [*workers,*acquired_routine_processes(w())]]
            self.assertEqual(w()['sites']['workshop']['food'],0)
            partition_opening=hashlib.sha256(json.dumps(w(),sort_keys=True).encode()).hexdigest()
            opening_actors=hashlib.sha256(json.dumps(r.ledger.actors(),sort_keys=True).encode()).hexdigest()
            settlements=[]
            for days in partitions:
                start_clock=w()['clock']; opening_food=w()['sites']['workshop']['food']; opening_stock=w()['sites']['workshop']['stock']
                prior_held=held()
                r.background(days,ps)
                ww=w()
                purchases=[q for q in ww.get('material_purchase_periods',[]) if q.get('start_clock')==start_clock and q.get('end_clock')==ww['clock']]
                wage_rows=[q for q in ww.get('wage_labor_periods',[]) if q.get('start_clock')==start_clock and q.get('end_clock')==ww['clock']]
                bought=sum(q['purchased_food_units'] for q in purchases)
                produced=sum(q.get('food_production',{}).get('food_output_units',0.) for q in wage_rows)
                self.assertLessEqual(bought,opening_food)
                self.assertAlmostEqual(ww['sites']['workshop']['food'],opening_food-bought+produced)
                self.assertAlmostEqual(ww['sites']['workshop']['stock'],opening_stock-produced)
                self.assertAlmostEqual(held(),prior_held+bought)
                settlements.append({'start':start_clock,'end':ww['clock'],'opening_food':opening_food,'bought':bought,'produced':produced,'held':held(),'stock':ww['sites']['workshop']['stock'],'purchase_refs':[q['id'] for q in purchases],'wage_refs':[q['id'] for q in wage_rows]})
                ss=(w(),r.ledger.actors(),r.ledger.events());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),ss);self.assertTrue(r.verify()['valid'])
            key=tuple(partitions)
            expected={(2,):0,(1,1):1,(4,):0,(2,2):2,(1,1,1,1):3}[key] if acquire and inputs else 0
            self.assertEqual(held(),expected)
            self.assertEqual(w()['sites']['workshop']['food'],inputs-expected)
            self.assertEqual(w()['accounts']['father'],.125*sum(partitions));self.assertEqual(w()['accounts']['neighbor'],.125*sum(partitions))
            action('mother','REST');action('mother','REST');action('mother','MOVE',object_ref='home')
            pre=nutrition();stock=held();nfeed=len(w()['material_feeding_events'])
            ctl['phase']='final_feed';x=r.step('mother')
            self.assertEqual((x['attempt'],x['status']),('FEED','PERFORMED' if expected else 'BLOCKED'))
            self.assertEqual(held(),stock-int(bool(expected)))
            self.assertEqual(len(w()['material_feeding_events']),nfeed+int(bool(expected)))
            if expected:self.assertGreater(nutrition(),pre)
            else:self.assertLessEqual(nutrition(),pre)
            self.assertTrue(r.verify()['valid'])
            row={'acquired':acquire,'inputs':inputs,'later_held_before':stock,'later_held_after':held(),'attempt':x['attempt'],'status':x['status'],'outcome':x.get('outcome'),'nutrition_before':pre,'nutrition_after':nutrition(),'workshop_food':w()['sites']['workshop']['food'],'father_account':w()['accounts']['father'],'neighbor_account':w()['accounts']['neighbor']}
            from um_sorok_organism.expectation_afterlife import lived_affect_standing
            from um_sorok_organism.constitution import materialize,actor_access,compose
            child=r.ledger.actor('nadia')[1]
            roots=[f for f in child['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
            formed=bool(expected and orientation!='DECLINE')
            self.assertEqual(len(ctl['received_offers']),int(bool(expected)))
            self.assertEqual(len(roots),int(formed))
            if roots:
                f=roots[0];self.assertTrue(lived_affect_standing(materialize(child,w()),f))
                self.assertIn(f['id'],{q['id'] for q in compose(materialize(child,w()),actor_access(child,w())).recruited})
                cut=deepcopy(child);ref=f['lived_affect']['basis']['current_event_ref'];cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['event_ref']!=ref]
                self.assertFalse(lived_affect_standing(materialize(cut,w()),f))
            preworld=hashlib.sha256(json.dumps(w(),sort_keys=True).encode()).hexdigest()
            snap=(w(),r.ledger.actors());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors()),snap)
            ctl['phase']='orient';action('nadia','ORIENT')
            ctl['phase']='call';before_comfort=r.ledger.actor('nadia')[1]['body']['comfort'];xx=r.step('nadia')
            after_comfort=r.ledger.actor('nadia')[1]['body']['comfort']
            approach=formed and orientation=='APPROACH'
            self.assertEqual((xx['attempt'],xx['status']),('SIGNAL','PERFORMED') if approach else ('WAIT','PERFORMED'))
            later=[f for f in r.ledger.actor('nadia')[1]['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT']
            self.assertEqual(len(later),int(approach))
            if approach:
                self.assertGreater(after_comfort,before_comfort)
                a=r.ledger.actor('nadia')[1];self.assertTrue(lived_affect_standing(materialize(a,w()),later[0]))
                self.assertEqual(later[0]['lived_affect']['depth'],2)
            self.assertTrue(r.verify()['valid'])
            row.update(partitions=partitions,partition_opening=partition_opening,opening_actors=opening_actors,settlements=settlements,orientation=orientation,preworld=preworld,received_offer=len(ctl['received_offers']),root_formed=formed,annotation=ctl.get('annotation'),later_attempt=xx['attempt'],later_status=xx['status'],later_affect=len(later),comfort_before=before_comfort,comfort_after=after_comfort)
            print('TEMPORAL_NATIVE',json.dumps(row,sort_keys=True),flush=True)
            return row
        finally:r.close()
    def test_ordinary_household_reproduction(self):
        rows=[]
        for acquire,inputs,orientation,partitions in [
            (True,3,'APPROACH',[2]),(True,3,'APPROACH',[1,1]),
            (True,3,'APPROACH',[4]),(True,3,'APPROACH',[2,2]),(True,3,'APPROACH',[1,1,1,1]),
            (True,3,'WITHHOLD',[1,1]),(True,3,'DECLINE',[1,1]),
            (False,3,'APPROACH',[1,1]),(True,0,'APPROACH',[1,1])]:
            with self.subTest(acquire=acquire,inputs=inputs,orientation=orientation,partitions=partitions),tempfile.TemporaryDirectory() as d:
                rows.append(self.arm(Path(d)/'life',acquire,inputs,orientation,partitions))
        self.assertEqual(len(rows),9)
        self.assertEqual(len({q['partition_opening'] for q in rows[:7]}),1)
        self.assertEqual(len({q['opening_actors'] for q in rows[:7]}),1)
        self.assertEqual(len({rows[i]['preworld'] for i in (1,5,6)}),1)
        self.assertEqual([q['later_held_before'] for q in rows[:5]],[0,1,0,2,3])
        self.assertEqual([q['root_formed'] for q in rows[:5]],[False,True,False,True,True])
if __name__=='__main__':unittest.main()
