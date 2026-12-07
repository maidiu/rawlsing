"""One cumulative actor-owned selector proposal, not a competing world."""
from pathlib import Path
import tempfile,unittest
from test_h43_m2_produced_cultural_life import world_with_forms,geometry,produced,FORM
from test_h42_m2_dependent_care import do
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.dependent_care import POLICY,active_grant
from um_sorok_organism.historical_formation import historical_form_standing
from neighbor_runtime import NeighborEncounter
import mii
INTEREST='child-marked-world-interest';TERM='material_surface:marked:yes'
class CompoundSelector(unittest.TestCase):
    def test_actual_production_care_child_formation_and_later_cultural_activity(self):
        for mode in ('formed','abstain','unmarked'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                state={'op':'WAIT','obj':None,'stage':'before'};seen=[]
                def model(task,p):
                    if task=='actor_attempt':
                        op=state['op'];who=p['actor']['id'];active={q['id'] for q in p['situated']['recruited']}
                        if state['stage']=='later' and who=='nadia' and INTEREST not in active:return {'task':task,'action':'WAIT'}
                        q=[q for q in p['practical_options'] if q['operation']==op and (state['obj'] is None or q['world_request'].get('material_object_ref')==state['obj']) and (op!='MARK_OBJECT' or q['world_request'].get('addressed_party_ref')=='circle')];seen.append(q)
                        if q and op!='WAIT':return {'task':task,'practical_option_id':q[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        e=p['experience'];refs=[c['id'] for c in e['perceived_cues'] if c.get('kind')=='performed_mark_object' and TERM in c.get('tags',[])]
                        if p['actor']['id']=='nadia' and state['stage']=='exercise' and e['own_action']=='MARK_OBJECT' and refs and mode!='abstain':
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':INTEREST,'kind':'MEDIATOR','content':'Marked surfaces are interesting to change.','cues':[TERM],'enables':['MARK_OBJECT'],'scope':{}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':refs,'prior_episode_refs':[],'source_form_refs':[]}}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=world_with_forms();w['sites']['workshop']['stock']=12;w['holdings']['neighbor']={'food':2}
                    w['dependent_care_programs']={'nursery':{'id':'nursery','policy':POLICY,'source_ref':'care-constitution','site':'workshop','providers':['neighbor'],'permitted_destinations':['home','workshop'],'places':1,'offer_window':5,'duration':25}}
                    people[0]['projects'].append({'id':'make-culture','object':'produce tangible cultural means','means':['MAKE_OBJECT'],'material_product_form_ref':FORM,'status':'active'})
                    for i,partner,means in [(2,'neighbor',['OFFER_DEPENDENT_CARE']),(1,'mother',['ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'])]:
                        people[i]['projects'].append({'id':'arrangement','object':'situated childcare','means':means,'status':'active','dependent_care_program_ref':'nursery','dependent_care_child_ref':'nadia','dependent_care_partner_ref':partner})
                    r.ledger.initialize(w,people);r.background(280,processes=[]);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
                    state.update(op='MAKE_OBJECT',obj=FORM);x=r.step('father');self.assertEqual((x['attempt'],x['status']),('MAKE_OBJECT','PERFORMED'));first=produced(r)
                    self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('arrival','MOVE',destination='workshop')['status'],'PERFORMED')
                    state.update(op='OFFER_DEPENDENT_CARE',obj=None);self.assertEqual(r.step('mother')['attempt'],'OFFER_DEPENDENT_CARE');state.update(op='ACCEPT_DEPENDENT_CARE');self.assertEqual(r.step('neighbor')['attempt'],'ACCEPT_DEPENDENT_CARE');self.assertIsNotNone(active_grant(r.ledger.world()[1],'neighbor','nadia'))
                    self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=first,destination='wave')['status'],'PERFORMED');state.update(op='INSPECT',obj=first,stage='first');self.assertEqual(r.step('nadia')['attempt'],'INSPECT');state.update(op='MARK_OBJECT',stage='exercise');x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('MARK_OBJECT','PERFORMED'))
                    child=r.ledger.actor('nadia')[1];self.assertEqual(INTEREST in child['forms'],mode!='abstain')
                    if mode!='abstain':self.assertTrue(historical_form_standing(child,child['forms'][INTEREST]))
                    self.assertEqual(child['projects'],[]);self.assertNotIn(INTEREST,r.ledger.actor('neighbor')[1]['forms']);n.contribute('leave','LEAVE');self.assertEqual(do(r,'neighbor','CARRY_OBJECT','home',first)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED');r.background(4,processes=[])
                    # A second real material production, not a renamed or reset prop.
                    state.update(op='MAKE_OBJECT',obj=FORM,stage='second');x=r.step('father');self.assertEqual(x['attempt'],'MAKE_OBJECT');self.assertEqual(x['status'],'PERFORMED');second=produced(r);self.assertNotEqual(first,second)
                    if mode!='unmarked':self.assertEqual(do(r,'neighbor','MARK_OBJECT','dot',second)['status'],'PERFORMED')
                    r.close();r=ConstitutiveRuntime(db,semantic=ValidatingSemanticService(CallbackLLMProvider(model)));state.update(op='MARK_OBJECT',obj=second,stage='later');x=r.step('nadia');self.assertEqual(x['attempt'],'MARK_OBJECT' if mode=='formed' else 'WAIT');w=r.ledger.world()[1]
                    self.assertEqual(w['material_objects'][first]['ordinary_state']['marks'][0],['wave','circle']);self.assertEqual(w['material_objects'][second].get('ordinary_state',{}).get('marks',[[],[]])[0],['dot','circle'] if mode=='formed' else ['dot'] if mode=='abstain' else [])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
