"""Actual optional personal formation from an independently composed material whole."""
from pathlib import Path
import tempfile,unittest
from test_h45_m2_shared_arrangement import finite_habitat
from test_h43_m2_produced_cultural_life import geometry,do,produced,FORM
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.material_objects import ordinary_arrangement
from neighbor_runtime import NeighborEncounter
import mii
TERM='ordinary_arrangement:count:2';FORM_ID='interest-in-material-wholes';MEANING='Looking at two things together has become interesting in its own right.'

class HistoricalArrangement(unittest.TestCase):
    def test_child_acquired_whole_relation_and_distinct_later_objects(self):
        for mode in ('formed','abstain','different'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                state={'stage':'before','obj':None}
                def cb(task,p):
                    if task=='actor_attempt':
                        if p['actor']['id']!='nadia':return {'task':task,'action':'WAIT'}
                        if state['stage']=='later' and FORM_ID not in {q['id'] for q in p['situated']['recruited']}:return {'task':task,'action':'WAIT'}
                        choices=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q['world_request'].get('material_object_ref')==state['obj']]
                        return {'task':task,'practical_option_id':choices[0]['option_id']} if choices else {'task':task,'action':'WAIT'}
                    if task=='development':
                        e=p['experience'];refs=[q['id'] for q in e['perceived_cues'] if q.get('kind')=='performed_inspect' and TERM in q.get('tags',[])]
                        if p['actor']['id']=='nadia' and state['stage']=='first' and e['own_action']=='INSPECT' and refs and mode!='abstain':
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':FORM_ID,'kind':'MEDIATOR','content':MEANING,'cues':[TERM],'enables':['INSPECT'],'scope':{}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':refs,'prior_episode_refs':[],'source_form_refs':[]}}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                sem=ValidatingSemanticService(CallbackLLMProvider(cb));db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=sem)
                try:
                    w,people=finite_habitat();r.ledger.initialize(w,people);r.background(280,processes=[]);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
                    self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');first=produced(r)
                    self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');second=produced(r)
                    self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');n.contribute('arrive','MOVE',destination='workshop');n.contribute('mark','MARK_OBJECT',target_object_ref=first,destination='wave')
                    state.update(stage='first',obj=first);x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'));child=r.ledger.actor('nadia')[1];self.assertEqual(FORM_ID in child['forms'],mode!='abstain');self.assertEqual(child['projects'],[])
                    if mode!='abstain':self.assertTrue(historical_form_standing(child,child['forms'][FORM_ID]))
                    # Actual distinct independent contributor moves old objects away.
                    n.contribute('take-first','CARRY_OBJECT',target_object_ref=first,destination='home');n.contribute('leave','LEAVE')
                    self.assertEqual(do(r,'neighbor','CARRY_OBJECT','home',second)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED')
                    self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');third=produced(r)
                    self.assertEqual(do(r,'father','REST')['status'],'PERFORMED')
                    self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');fourth=produced(r)
                    if mode=='different':self.assertEqual(do(r,'neighbor','PLACE_OBJECT','ledge',fourth)['status'],'PERFORMED')
                    r.background(4,processes=[]);r.close();r=ConstitutiveRuntime(db,semantic=sem);state.update(stage='later',obj=third)
                    x=r.step('nadia');self.assertEqual(x['attempt'],'INSPECT' if mode=='formed' else 'WAIT');w=r.ledger.world()[1];self.assertEqual(ordinary_arrangement(w,w['material_objects'][third])['visible_count'],1 if mode=='different' else 2);self.assertEqual(r.ledger.actor('nadia')[1]['projects'],[]);self.assertTrue(r.verify()['valid']);print('H45',mode,x['attempt'],flush=True)
                finally:r.close()
if __name__=='__main__':unittest.main()
