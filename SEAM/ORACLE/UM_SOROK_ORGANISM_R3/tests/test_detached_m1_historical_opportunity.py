"""Finite private opportunities across continuing actual history, not forgetting."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.reflective_regulation import (
    offer_private_comparisons, private_product_memory_standing)


class HistoricalOpportunity(unittest.TestCase):
    def test_distinct_origin_window(self):
        from um_sorok_organism.reflective_regulation import _bounded_private_options
        # Pure allocation discriminant: no fabricated source is admitted by this helper.
        rows=[{'rehearsal_id':str(i),'memory_event_ref':'recent'} for i in range(20)]
        rows += [{'rehearsal_id':'old','memory_event_ref':'older'}]
        seen=set()
        for clock in range(40):
            offered=_bounded_private_options(rows,clock,12)
            self.assertEqual(len(offered),12)
            self.assertEqual({q['memory_event_ref'] for q in offered},{'recent','older'})
            seen.update(q['rehearsal_id'] for q in offered)
        self.assertEqual(seen,{q['rehearsal_id'] for q in rows})

    def test_actual_old_memory_returns_and_is_used(self):
        self.history_course()

    def test_actual_old_affect_can_become_object_of_new_affect(self):
        self.history_course(typed=True)

    def history_course(self,typed=False):
        count=11 if typed else 18
        last='visit '+str(count-1)
        def roster(rows):
            return [q for q in rows if ('lived_affect_object' in q)==typed]
        ctl={'phase':'make','i':0,'object':None,'selected':False}
        def policy(task,p):
            who=p.get('actor',{}).get('id')
            if task=='expression':
                self.assertNotIn('private old-and-new',canonical(p))
                return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                if who=='maker' and ctl['phase']=='make':
                    return {'task':task,'action':'MAKE_OBJECT','project_id':'make'}
                if who=='person' and ctl['phase']=='inspect':
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==ctl['object'] and not q.get('project_id')]
                    self.assertEqual(len(rows),1)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if who=='person' and ctl['phase']=='compare':
                    rows=roster(p.get('private_comparison_options',[]))
                    old=[q for q in rows if q.get('remembered_content_hypothesis')=='visit 0']
                    new=[q for q in rows if q.get('remembered_content_hypothesis')==last]
                    if old and new:
                        ctl['selected']=True
                        return {'task':task,'action':'WAIT','private_rehearsal_id':old[0]['rehearsal_id'],'private_rehearsal_companion_id':new[0]['rehearsal_id'],'private_rehearsal_content':'private old-and-new'}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            cs=[]
            if who=='person' and ctl['phase']=='inspect' and p['experience']['own_action']=='INSPECT':
                cs=[{'kind':'MEMORY','content':'visit '+str(ctl['i']),'cue_terms':['material_object']}]
                if typed:
                    cue=next(q for q in p['experience']['perceived_cues'] if q['kind']=='performed_inspect' and q.get('source_actor')=='person')
                    b,=[q for q in p['historically_possible_lived_affects'] if q['current_cue_ref']==cue['id'] and q['object_affect_ref'] is None]
                    cs.insert(0,{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Significance '+str(ctl['i']),'personal_sense':'A particular encounter '+str(ctl['i']),'course_orientation':'NO_DIRECT_TENDENCY'})
            if who=='person' and ctl['phase']=='compare' and ctl['selected']:
                cs=[{**p['historically_possible_private_product_memory'],'cue_terms':[]}]
                if typed:
                    b,=[q for q in p['historically_possible_lived_affects'] if q.get('plural_affective_objects')]
                    cs.insert(0,{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Two distinct occasions','personal_sense':'A changed relation to earlier experiences','course_orientation':'NO_DIRECT_TENDENCY','recruitment_terms':[b['cue_terms'][0]]})
            return {'task':task,'candidates':cs}
        service=ValidatingSemanticService(CallbackLLMProvider(policy))
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'life.db');r=ConstitutiveRuntime(path,semantic=service)
            try:
                a=adult('person','Mara');a['projects']=[];a['body'].update(rest=.99,nutrition=.99)
                m=adult('maker','Maker');m['projects']=[{'id':'make','object':'ordinary worked things','means':['MAKE_OBJECT'],'status':'active'}]
                r.ledger.initialize(blank_world(),[a,m]);self.assertEqual(r.step('maker')['status'],'PERFORMED')
                ctl['object']=next(iter(r.ledger.world()[1]['material_objects']))
                for i in range(count):
                    ctl.update(phase='inspect',i=i);self.assertEqual(r.step('person')['attempt'],'INSPECT')
                    ctl['phase']='idle';r.step('person',requested_action='REST')
                    if i%4==0:r.step('person',requested_action='EAT')
                state=r.ledger.actor('person')[1];clock=r.ledger.world()[1]['clock'];self.assertEqual(len(state['memories']),count)
                old=state['memories'][0];self.assertEqual(old['content'],'visit 0');snapshot=deepcopy(state)
                union=set()
                for k in range(clock,clock+18):
                    q=roster(offer_private_comparisons(state,k,'home',['WAIT','REST','ORIENT']));self.assertLessEqual(len(q),8 if typed else 12)
                    self.assertIn(last,{x['remembered_content_hypothesis'] for x in q});union.update(x['remembered_content_hypothesis'] for x in q)
                self.assertEqual(union,{'visit '+str(i) for i in range(count)})
                self.assertEqual(state,snapshot)
                broken=deepcopy(state);broken['evidence_paths']=[x for x in broken['evidence_paths'] if x['event']!=old['origin'][0]]
                for k in range(clock,clock+18):self.assertNotIn('visit 0',{x['remembered_content_hypothesis'] for x in roster(offer_private_comparisons(broken,k,'home',['WAIT','REST','ORIENT']))})
                self.assertEqual(offer_private_comparisons(state,clock,'home',['WAIT','REST'],body={**state['body'],'language':0}),[])
                r.close();r=ConstitutiveRuntime(path,semantic=service);self.assertEqual(r.ledger.actor('person')[1],snapshot)
                for _ in range(20):
                    ctl['phase']='compare';self.assertEqual(r.step('person')['attempt'],'WAIT')
                    if ctl['selected']:break
                self.assertTrue(ctl['selected'])
                state=r.ledger.actor('person')[1];product=next(m for m in state['memories'] if m['content']=='private old-and-new')
                self.assertTrue(private_product_memory_standing(state,'person',product));self.assertTrue(r.verify()['valid'])
                if typed:
                    parents={f['id']:f for f in snapshot['forms'].values() if f.get('lived_affect')}
                    self.assertEqual(len(parents),count)
                    f,=[f for f in state['forms'].values() if f.get('lived_affect',{}).get('depth')==2]
                    self.assertTrue(lived_affect_standing(state,f));self.assertEqual(len(f['lived_affect']['basis']['plural_affective_objects']),2)
                    for ref,p in parents.items():self.assertEqual(state['forms'][ref],p)
                    bad=deepcopy(state);ref=f['lived_affect']['basis']['plural_affective_objects'][0]['form_ref'];bad['forms'].pop(ref)
                    self.assertFalse(lived_affect_standing(bad,f))
                self.assertNotIn('private old-and-new',canonical(r.ledger.world()[1]));self.assertNotIn('private old-and-new',canonical(r.ledger.actor('maker')[1]))
                print('HISTORICAL_OPPORTUNITY typed',typed,'actual memories',count,'reached',len(union),'private product',product['id'],flush=True)
            finally:r.close()
