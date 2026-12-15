"""Continuing actual model-origin reciprocal life into independent bodily exploration and optional new organization.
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
class CaptureComplete(RuntimeError):pass

def model_bridge(task,p,slot=None):
    slot=slot or task
    # Capture actual semantic service input, never invent the packet or issue
    # a proposal before a real model has read that packet. Replay must match.
    canonical=json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=True)
    digest=hashlib.sha256(canonical.encode()).hexdigest()
    source=Path(__file__).with_name('semantic_exploration_continuation_decisions.json')
    decisions=json.loads(source.read_text()) if source.exists() else {}
    row=decisions.get(slot)
    if row is None:
        print('MODEL_ENCOUNTER_CAPTURE',json.dumps({'slot':slot,'task':task,'digest':digest,'packet':p},sort_keys=True),flush=True)
        raise CaptureComplete(slot)
    if row['packet_sha256']!=digest or row['proposal'].get('task')!=task:
        raise ValueError('MODEL_ENCOUNTER_PACKET_MISMATCH')
    print('MODEL_ENCOUNTER_APPLIED',json.dumps({'slot':slot,'task':task,'digest':digest,'proposal':row['proposal']},sort_keys=True),flush=True)
    return deepcopy(row['proposal'])

class ContinuingHousehold(unittest.TestCase):
    def arm(self,db,acquire,inputs,orientation,adult_orientation,feed_orientation,conflict_choice):
        ctl={'phase':'buy','received_offers':[],'call_offers':[],'adult_offers':[],'adult_basis':None,'child_obstruction_offers':[],'adult_care_offers':[],'recovery_feed_offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p.get('requesting_actor'):
                    if ctl['phase']=='call' and p['actor']['id']=='mother':
                        out=model_bridge(task,p,'mother_response');ctl['model_mother']=deepcopy(out);return out
                    return {'task':task,'action':'REFUSE'}
                if p['actor']['id']=='nadia' and ctl['phase']=='wider_life':
                    out=model_bridge(task,p,'wider_life')
                    selected=[q for q in p['practical_options'] if q['option_id']==out.get('practical_option_id')]
                    ctl['wider_operation']=selected[0]['operation'] if selected else out.get('action')
                    ctl['wider_proposal']=deepcopy(out)
                    return out
                if p['actor']['id']=='nadia' and ctl['phase']=='after_exploration':
                    recruited={f['id'] for f in p['situated']['recruited']}
                    self.assertTrue(set(ctl['all_cycle_affects']+ctl['exploration_affect_refs'])<=recruited)
                    out=model_bridge(task,p,'after_exploration')
                    selected=[q for q in p['practical_options'] if q['option_id']==out.get('practical_option_id')]
                    ctl['after_operation']=selected[0]['operation'] if selected else out.get('action')
                    ctl['after_recruited']=sorted(recruited);return out
                if p['actor']['id']=='nadia' and ctl['phase']=='next':
                    forms=p['situated']['recruited'];recruited={f['id'] for f in forms}
                    self.assertTrue(set(ctl['all_cycle_affects'])<=recruited)
                    out=model_bridge(task,p,'child_next')
                    selected=[q for q in p['practical_options'] if q['option_id']==out.get('practical_option_id')]
                    ctl['next_operation']=selected[0]['operation'] if selected else out.get('action')
                    ctl['next_recruited']=sorted(recruited);return out
                if p['actor']['id']=='nadia' and ctl['phase']=='call':
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request'].get('addressed_party_ref')=='mother']
                    self.assertEqual(len(rows),1)
                    ann=rows[0].get('particular_care_affective_currents_analytic_only',{});ctl['annotation']=deepcopy(ann)
                    self.assertEqual(ann.get('status'),'UNRESOLVED_PARTICULAR_CONTRADICTION')
                    out=model_bridge(task,p);ctl['model_action']=deepcopy(out)
                    return out
                if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                if ctl['phase']=='adult_later':
                    active=[f for f in p.get('situated',{}).get('recruited',[]) if ctl['adult_basis'] is not None and f.get('lived_affect',{}).get('basis')==ctl['adult_basis']]
                    options=[q for q in p['practical_options'] if q.get('operation')=='CARE' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='nadia']
                    ctl['adult_choice']={'active':[(f['id'],f['lived_affect']['course_orientation']) for f in active],'care_options':len(options)}
                    if any(f['lived_affect']['course_orientation']=='APPROACH' for f in active) and options:
                        return {'task':task,'practical_option_id':options[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                if ctl['phase'] in ('buy','replenish'):
                    rows=[q for q in p['practical_options'] if q.get('operation')=='BUY_FOOD' and q.get('project_id')=='shopping']
                elif ctl['phase'] in ('feed','final_feed','recovery_feed'):
                    rows=[q for q in p['practical_options'] if q.get('operation')=='FEED' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='nadia']
                    rows=sorted(rows,key=lambda q:q.get('selected_feeding_source')!='GIVER_HELD_FOOD')
                else:rows=[]
                if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if p['actor']['id']=='nadia':
                offers=p.get('historically_possible_lived_affects',[])
                if ctl['phase']=='wider_life':
                    out=model_bridge(task,p,'wider_development')
                    ctl['wider_development']=deepcopy(out)
                    return out
                if ctl['phase']=='next' and p['experience'].get('own_action')=='PRACTICE':
                    out=model_bridge(task,p,'exploration_development');ctl['exploration_development']=deepcopy(out);return out
                if ctl['phase']=='final_feed':
                    ctl['child_obstruction_offers']=deepcopy([q for q in offers if q['source_kind']=='RECEIVED_SIGN' and 'attempt_not_completed' in q.get('cue_terms',[])])
                if ctl['phase']=='adult_later' and p['experience'].get('own_action')=='RECEIVED_CARE':
                    rows=[q for q in offers if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual(len(rows),1);ctl['adult_care_offers']=deepcopy(rows)
                    if orientation=='DECLINE':return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'another actual received care','personal_sense':'This separate bodily encounter can acquire significance.','course_orientation':orientation}]}
                if ctl['phase']=='recovery_feed' and p['experience'].get('own_action')=='RECEIVED_FEEDING':
                    rows=[q for q in offers if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual(len(rows),1);ctl['recovery_feed_offers']=deepcopy(rows)
                    if feed_orientation=='DECLINE':return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'new actual nourishment','personal_sense':'This subsequent actual nourishment can acquire a distinct significance.','course_orientation':feed_orientation}]}
                if ctl['phase']=='final_feed' and p['experience'].get('own_action')=='RECEIVED_FEEDING':
                    rows=[q for q in offers if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual(len(rows),1);ctl['received_offers']=deepcopy(rows)
                    if orientation=='DECLINE':return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'materially received nourishment','personal_sense':'Bodily significance of this actual feeding relation.','course_orientation':orientation}]}
                if ctl['phase']=='orient':
                    from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
                    return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                if ctl['phase']=='call':
                    rows=[q for q in offers if q['source_kind'] in ('PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT','PARTICULAR_CALL_NONRESPONSE_AFFECT')]
                    ctl['call_offers']=deepcopy(rows)
                    if rows:
                        self.assertGreaterEqual(len(rows),1)
                        out=model_bridge(task,p);ctl['model_development']=deepcopy(out)
                        return out
                return {'task':task,'candidates':[]}
            if ctl['phase']=='final_feed' and p['actor']['id']=='mother' and p['experience'].get('own_action')=='FEED':
                # The generic received sign does not license knowing the hidden
                # cause of blockage or pretending that the child received food.
                offers=p.get('historically_possible_lived_affects',[])
                rows=[q for q in offers if q['source_kind']=='RECEIVED_SIGN' and q.get('object_affect_ref') is None and 'attempt_not_completed' in q.get('cue_terms',[]) and 'feed' in q.get('cue_terms',[])]
                ctl['adult_offers']=deepcopy(rows)
                ctl['adult_seen_signs']=deepcopy(p['experience'].get('perceived_cues',[]))
                if rows and adult_orientation!='DECLINE':
                    self.assertEqual(len(rows),1)
                    ctl['adult_basis']=deepcopy(rows[0])
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'unfinished care activity','personal_sense':'An attempted way of attending has not come about; another possibility may matter.','course_orientation':adult_orientation}]}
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
            r.background(2,ps)
            self.assertEqual(held(),0);self.assertEqual(w()['sites']['workshop']['food'],inputs)
            self.assertEqual(w()['accounts']['father'],.25);self.assertEqual(w()['accounts']['neighbor'],.25)
            r.background(2,ps)
            expected=2 if acquire and inputs else 0
            self.assertEqual(held(),expected)
            self.assertEqual(w()['sites']['workshop']['food'],inputs-expected)
            self.assertEqual(w()['accounts']['father'],.5);self.assertEqual(w()['accounts']['neighbor'],.5)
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
            adult=r.ledger.actor('mother')[1]
            aforms=[f for f in adult['forms'].values() if ctl['adult_basis'] is not None and f.get('lived_affect',{}).get('basis')==ctl['adult_basis']]
            self.assertEqual(len(ctl['adult_offers']),int(not expected),{'adult_offers':ctl['adult_offers'],'seen':ctl.get('adult_seen_signs')})
            adult_formed=not expected and adult_orientation!='DECLINE'
            self.assertEqual(len(aforms),int(adult_formed))
            if aforms:
                f=aforms[0];self.assertTrue(lived_affect_standing(materialize(adult,w()),f))
                cut=deepcopy(adult);ev=f['lived_affect']['basis']['current_event_ref']
                cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes'] if q['event_ref']!=ev]
                self.assertFalse(lived_affect_standing(materialize(cut,w()),f))
            original_child_form=formed
            adult_follow=None;care_root=False
            snap=(w(),r.ledger.actors());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors()),snap)
            if not expected:
                ctl['phase']='adult_later'
                old_n=nutrition();old_c=r.ledger.actor('nadia')[1]['body']['comfort'];old_events=len(r.ledger.actor('nadia')[1].get('experienced_care_events',[]))
                y=r.step('mother')
                adult_approach=adult_formed and adult_orientation=='APPROACH'
                self.assertEqual((y['attempt'],y['status']),('CARE','PERFORMED') if adult_approach else ('WAIT','PERFORMED'),ctl.get('adult_choice'))
                adult_follow={'attempt':y['attempt'],'status':y['status'],'comfort_before':old_c,'comfort_after':r.ledger.actor('nadia')[1]['body']['comfort'],'nutrition_before':old_n,'nutrition_after':nutrition(),'care_count_before':old_events,'care_count_after':len(r.ledger.actor('nadia')[1].get('experienced_care_events',[]))}
                self.assertLessEqual(nutrition(),old_n)
                self.assertEqual(len(ctl['adult_care_offers']),int(adult_approach))
                if adult_approach:
                    self.assertGreater(adult_follow['comfort_after'],old_c)
                    self.assertEqual(adult_follow['care_count_after'],old_events+1)
                else:self.assertEqual(adult_follow['care_count_after'],old_events)
                child=r.ledger.actor('nadia')[1]
                new=[f for f in child['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
                care_root=adult_approach and orientation!='DECLINE'
                self.assertEqual(len(new),int(care_root))
                formed=care_root
                if new:
                    f=new[0];self.assertTrue(lived_affect_standing(materialize(child,w()),f))
                    cut=deepcopy(child);ev=f['lived_affect']['basis']['current_event_ref'];cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['event_ref']!=ev]
                    self.assertFalse(lived_affect_standing(materialize(cut,w()),f))
            # Distinct local organization does not itself become a workshop motive.
            self.assertFalse(expected)
            ctl['phase']='quiet'
            action('mother','REST');action('mother','REST');action('mother','MOVE',object_ref='workshop')
            aa=r.ledger.actor('mother')[1]
            af=[f for f in aa['forms'].values() if ctl['adult_basis'] is not None and f.get('lived_affect',{}).get('basis')==ctl['adult_basis']]
            active={q['id'] for q in compose(materialize(aa,w()),actor_access(aa,w())).recruited}
            cross={'standing':bool(af and lived_affect_standing(materialize(aa,w()),af[0])),'recruited':bool(af and af[0]['id'] in active)}
            self.assertEqual(cross,{'standing':adult_formed,'recruited':False})
            prior_money=w()['accounts']['mother'];prior_food=w()['sites']['workshop']['food']
            ctl['phase']='replenish';buy=r.step('mother')
            if inputs:
                self.assertEqual((buy['attempt'],buy['status']),('BUY_FOOD','PERFORMED'))
                self.assertEqual(held(),1);self.assertEqual(w()['accounts']['mother'],prior_money-.25)
                self.assertEqual(w()['sites']['workshop']['food'],prior_food-1)
            else:
                self.assertIn((buy['attempt'],buy['status']),[('BUY_FOOD','BLOCKED'),('WAIT','PERFORMED')])
                self.assertEqual(held(),0);self.assertEqual(w()['accounts']['mother'],prior_money)
                self.assertEqual(w()['sites']['workshop']['food'],prior_food)
            ctl['phase']='quiet';action('mother','REST');action('mother','REST');action('mother','MOVE',object_ref='home')
            before_n=nutrition();before_count=len(w()['material_feeding_events'])
            ctl['phase']='recovery_feed';feed=r.step('mother')
            self.assertEqual((feed['attempt'],feed['status']),('FEED','PERFORMED' if inputs else 'BLOCKED'))
            self.assertEqual(len(w()['material_feeding_events']),before_count+int(bool(inputs)))
            self.assertEqual(len(ctl['recovery_feed_offers']),int(bool(inputs)))
            if inputs:self.assertGreater(nutrition(),before_n)
            else:self.assertLessEqual(nutrition(),before_n)
            recovered={'buy':buy['attempt'],'buy_status':buy['status'],'feed':feed['attempt'],'feed_status':feed['status'],'nutrition_before':before_n,'nutrition_after':nutrition(),'source_count_delta':len(w()['material_feeding_events'])-before_count}
            child=r.ledger.actor('nadia')[1]
            new_roots=[f for f in child['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
            self.assertEqual(len(new_roots),int(care_root)+int(bool(inputs) and feed_orientation!='DECLINE'))
            orient_set={f['lived_affect']['course_orientation'] for f in new_roots}
            for f in new_roots:
                self.assertTrue(lived_affect_standing(materialize(child,w()),f))
                cut=deepcopy(child);ev=f['lived_affect']['basis']['current_event_ref']
                cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['event_ref']!=ev]
                self.assertFalse(lived_affect_standing(materialize(cut,w()),f))
                for g in new_roots:
                    if g['id']!=f['id']:self.assertTrue(lived_affect_standing(materialize(cut,w()),g))
            before_call_snapshot=(w(),r.ledger.actors(),r.ledger.events());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),before_call_snapshot)
            ctl['phase']='orient';action('nadia','ORIENT')
            ctl['phase']='call';before_comfort=r.ledger.actor('nadia')[1]['body']['comfort']
            before_capture=(w(),r.ledger.actors(),r.ledger.events())
            try:xx=r.step('nadia')
            except CaptureComplete as exc:
                self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),before_capture)
                self.assertTrue(r.verify()['valid'])
                print('MODEL_ENCOUNTER_CAPTURE_ABORT_NO_COMMIT',str(exc),flush=True)
                return {'capture':str(exc)}
            after_comfort=r.ledger.actor('nadia')[1]['body']['comfort']
            self.assertEqual(orient_set,{'APPROACH','WITHHOLD'})
            approach=bool(ctl['model_action'].get('practical_option_id') or ctl['model_action'].get('action')=='SIGNAL')
            if orient_set=={'APPROACH','WITHHOLD'}:self.assertEqual(ctl['annotation']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
            self.assertEqual(xx['attempt'],'SIGNAL' if approach else 'WAIT')
            self.assertIn(xx['status'],('PERFORMED','PARTIAL'))
            if ctl.get('model_mother',{}).get('action')=='CARE':self.assertEqual(xx['status'],'PERFORMED')
            later=[f for f in r.ledger.actor('nadia')[1]['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind') in ('PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT','PARTICULAR_CALL_NONRESPONSE_AFFECT')]
            selected=len(ctl.get('model_development',{}).get('candidates',[]))
            self.assertEqual(len(later),selected)
            if approach:
                if xx['status']=='PERFORMED':self.assertGreater(after_comfort,before_comfort)
                if selected:
                    a=r.ledger.actor('nadia')[1];self.assertTrue(lived_affect_standing(materialize(a,w()),later[0]))
                    self.assertEqual(later[0]['lived_affect']['depth'],2)
            self.assertTrue(r.verify()['valid'])
            cycle_affects=new_roots+later
            ctl['all_cycle_affects']=[f['id'] for f in cycle_affects]
            self.assertEqual(len(later),1,'model-selected formation required for this explicit cycle witness')
            after_child=r.ledger.actor('nadia')[1]
            for f in cycle_affects:self.assertTrue(lived_affect_standing(materialize(after_child,w()),f))
            source_parent=later[0]['lived_affect']['basis']['object_affect_ref']
            self.assertIn(source_parent,[f['id'] for f in new_roots])
            cut=deepcopy(after_child);ev=later[0]['lived_affect']['basis']['current_event_ref']
            cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['event_ref']!=ev]
            if later[0]['lived_affect']['basis']['source_kind']=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT':
                self.assertFalse(lived_affect_standing(materialize(cut,w()),later[0]))
                for f in new_roots:self.assertTrue(lived_affect_standing(materialize(cut,w()),f))
            sn=(w(),r.ledger.actors(),r.ledger.events());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),sn)
            ctl['phase']='next'
            before_next=(w(),r.ledger.actors(),r.ledger.events())
            try:next_result=r.step('nadia')
            except CaptureComplete as exc:
                self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),before_next)
                self.assertTrue(r.verify()['valid'])
                print('MODEL_ENCOUNTER_CAPTURE_ABORT_NO_COMMIT',str(exc),flush=True)
                return {'capture':str(exc)}
            self.assertEqual(next_result['attempt'],ctl['next_operation'])
            self.assertEqual(next_result['status'],'PERFORMED')
            # Formation is independently optional; actual practice must not
            # be confused with a fully acquired purpose or technical mastery.
            child_after_explore=r.ledger.actor('nadia')[1]
            newly_formed=[f for f in child_after_explore['forms'].values() if f['id'] not in ctl['all_cycle_affects']]
            ctl['exploration_result']={'body':deepcopy(child_after_explore['body']),'new_forms':newly_formed,
                'proposal':ctl.get('exploration_development'),'receipt':next_result.get('receipt')}
            for f in newly_formed:
                if f.get('lived_affect'):self.assertTrue(lived_affect_standing(materialize(child_after_explore,w()),f))
            for f in cycle_affects:self.assertTrue(lived_affect_standing(materialize(child_after_explore,w()),f))
            self.assertTrue(r.verify()['valid'])
            self.assertEqual(len(newly_formed),1)
            ctl['exploration_affect_refs']=[f['id'] for f in newly_formed]
            new_affect=newly_formed[0]
            self.assertEqual(new_affect['lived_affect']['basis']['source_kind'],'RECEIVED_SIGN')
            cut=deepcopy(child_after_explore);ev=new_affect['lived_affect']['basis']['current_event_ref']
            cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes'] if q['event_ref']!=ev]
            self.assertFalse(lived_affect_standing(materialize(cut,w()),new_affect))
            for f in cycle_affects:self.assertTrue(lived_affect_standing(materialize(cut,w()),f))
            snap=(w(),r.ledger.actors(),r.ledger.events());r.close();r=open_rt();self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),snap)
            ctl['phase']='after_exploration'
            before=r.ledger.actor('nadia')[1]['body'];before_capture=(w(),r.ledger.actors(),r.ledger.events())
            try:after=r.step('nadia')
            except CaptureComplete as exc:
                self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),before_capture)
                self.assertTrue(r.verify()['valid'])
                print('MODEL_ENCOUNTER_CAPTURE_ABORT_NO_COMMIT',str(exc),flush=True)
                return {'capture':str(exc)}
            self.assertEqual(after['attempt'],ctl['after_operation'])
            self.assertTrue(r.verify()['valid'])
            final_child=r.ledger.actor('nadia')[1]
            for f in cycle_affects+newly_formed:self.assertTrue(lived_affect_standing(materialize(final_child,w()),f))
            row['after_exploration']={'attempt':after['attempt'],'status':after['status'],'before_body':before,'after_body':final_child['body'],'recruited':ctl['after_recruited'],'receipt':after.get('receipt'),'own_practice_cut_invalidates_only_new':True}
            row.update(exploration_result=ctl['exploration_result'],next_act={'attempt':next_result['attempt'],'status':next_result['status'],'recruited':ctl['next_recruited']},model_mother=ctl.get('model_mother'),cycle_affect_refs=ctl['all_cycle_affects'],new_parent=source_parent,cross_setting=cross,recovery=recovered,root_orientations=sorted(orient_set),root_count=len(new_roots),feed_orientation=feed_orientation,conflict_choice=conflict_choice,orientation=orientation,adult_orientation=adult_orientation,preworld=preworld,received_offer=len(ctl['received_offers']),root_formed=original_child_form,adult_offers=len(ctl['adult_offers']),adult_formed=adult_formed,adult_basis=ctl['adult_basis'],adult_follow=adult_follow,adult_choice=ctl.get('adult_choice'),child_generic_obstruction_offers=len(ctl['child_obstruction_offers']),later_care_root=care_root,annotation=ctl.get('annotation'),later_attempt=xx['attempt'],later_status=xx['status'],later_affect=len(later),comfort_before=before_comfort,comfort_after=after_comfort)
            print('MODEL_EXPLORATION_CONTINUATION_NATIVE',json.dumps(row,sort_keys=True),flush=True)
            # New continuation: the same settled actor/world/event ledger, not a reset.
            old=(w(),r.ledger.actors(),r.ledger.events())
            r.close();r=open_rt()
            self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),old)
            ctl['phase']='wider_life'
            try:wide=r.step('nadia')
            except CaptureComplete as exc:
                self.assertEqual((w(),r.ledger.actors(),r.ledger.events()),old)
                self.assertTrue(r.verify()['valid'])
                print('MODEL_WIDER_CAPTURE_ABORT_NO_COMMIT',str(exc),flush=True)
                return {'capture':str(exc)}
            self.assertEqual(wide['attempt'],ctl['wider_operation'])
            self.assertTrue(r.verify()['valid'])
            a=r.ledger.actor('nadia')[1]
            for f in cycle_affects+newly_formed:
                self.assertTrue(lived_affect_standing(materialize(a,w()),f))
            row['wider_life']={'attempt':wide['attempt'],'status':wide['status'],
                'proposal':ctl['wider_proposal'],'development':ctl.get('wider_development'),
                'body_before':final_child['body'],'body_after':a['body'],
                'new_form_ids':sorted(set(a['forms'])-set(final_child['forms'])),
                'clock_before':old[0]['clock'],'clock_after':w()['clock']}
            print('MODEL_WIDER_LIFE_NATIVE',json.dumps(row['wider_life'],sort_keys=True),flush=True)
            return row
        finally:r.close()
    def test_ordinary_household_reproduction(self):
        rows=[]
        with tempfile.TemporaryDirectory() as d:
            row=self.arm(Path(d)/'life',False,3,'APPROACH','APPROACH','WITHHOLD','MODEL')
            self.assertTrue(row.get('capture') in ('actor_attempt','mother_response','development','child_next','exploration_development','after_exploration','wider_life','wider_development') or row['later_attempt'] in ('SIGNAL','WAIT'))
if __name__=='__main__':unittest.main()
