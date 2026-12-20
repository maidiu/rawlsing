"""Actual material production enters independent, plural cultural life."""
from pathlib import Path
from copy import deepcopy
import tempfile, unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter, _public_material_projection
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_objects import PRODUCT_FORM_POLICY, ordinary_object_state, ordinary_surface, validate_ordinary_product, material_objects_present
from um_sorok_organism.dependent_care import POLICY,active_grant
from um_sorok_organism.types import canonical
from test_h40_m2_household_reproduction import household_world,act
from test_h42_m2_dependent_care import do,registered
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK

FORM='cultural-tablet'; SECRET='authored-material-form-source-not-phenomenal'
def world_with_forms():
    w,people=household_world();w['ordinary_route_network']['edges'][0]['last_clock']=1000
    for site,surfaces in [('home',['table','shelf']),('workshop',['bench','ledge']),('hall',['floor'])]:w['sites'][site]['ordinary_surfaces']=surfaces
    w['sites']['workshop']['material_use_grants']=['father'];w['sites']['workshop']['ordinary_product_forms']={FORM:{'id':FORM,'source_ref':SECRET,'policy':PRODUCT_FORM_POLICY,'controller':'workshop_steward','surface':'bench','faces':[{'hue':'red','contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'striped'}],'participants':['father','mother','neighbor','nadia','visitor'],'destinations':['workshop','home'],'marking':{'markers':['father','neighbor','nadia','visitor'],'erasers':['neighbor','nadia'],'forms':['circle','wave','dot'],'capacity':4,'budget':8}}}
    return w,people

def geometry(n,people):
    n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},'actor_conditions':{a['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in people}},request_id='geometry')

def produced(r):return next(x['worked_material_object_ref'] for x in reversed(r.ledger.world()[1]['public_history']) if x['action']=='MAKE_OBJECT' and x['status']=='PERFORMED')

class ProducedCulturalLife(unittest.TestCase):
    def test_production_care_authorship_and_changed_material_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=world_with_forms();people[0]['location']='home';w['sites']['workshop']['stock']=4;w['sites']['hall']['stock']=60;w['accounts']['workshop_steward']=100.;w['holdings']['neighbor']={'food':2}
                w['institutional_supply_contracts']=[contract('food-inputs',HALL,WORK,units=3,first=2,last=90,interval=3)]
                w['dependent_care_programs']={'nursery':{'id':'nursery','policy':POLICY,'source_ref':'private-care','site':'workshop','providers':['neighbor'],'permitted_destinations':['home','workshop'],'places':1,'offer_window':5,'duration':20}}
                r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(do(r,'father','MOVE',obj='workshop')['status'],'PERFORMED');self.assertEqual(do(r,'father','WORK')['status'],'PERFORMED')
                stock=r.ledger.world()[1]['sites']['workshop']['stock'];self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');obj=produced(r);w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],stock-2);self.assertEqual(w['material_objects'][obj]['owner'],'workshop_steward')
                self.assertEqual(do(r,'father','MARK_OBJECT','circle',obj)['status'],'PERFORMED')
                geometry(n,people);self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('visit','MOVE',destination='workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'mother','OFFER_DEPENDENT_CARE','neighbor','nadia')['status'],'PERFORMED');o=r.ledger.world()[1]['dependent_care_history'][-1]['id'];self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED');grant=active_grant(r.ledger.world()[1],'neighbor','nadia');self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED')
                self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=obj,destination='wave')['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','FEED','nadia')['status'],'PERFORMED')
                n.contribute('look','LOOK',target_object_ref=obj);s=canonical(n.private_surface(n.new_private_profile(),command='look',target=obj));self.assertIn('wave',s);self.assertNotIn(SECRET,s);self.assertNotIn('workshop_steward',s)
                dep=n.contribute('leave','LEAVE');start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,100,4);p2=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia')
                # The visitor is absent during the caregiver's actual additional act.
                self.assertEqual(do(r,'neighbor','TURN_OBJECT',obj=obj)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MARK_OBJECT','dot',obj)['status'],'PERFORMED')
                # Continue the existing independent life rather than fabricating daily acts.
                start=r.ledger.world()[1]['clock'];pub=deepcopy(r.ledger.world()[1]['public_history']);human=deepcopy(r.ledger.world()[1]['neighbor_user_events'])
                result=n.continue_absent_life_until(dep['event_ref'],45,period_processes=[p,p2],max_segments=100,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1});self.assertEqual(result['status'],'AT_OR_PAST_ABSENCE_TARGET')
                w=r.ledger.world()[1];self.assertEqual(w['public_history'],pub);self.assertEqual(w['neighbor_user_events'],human);self.assertIsNone(active_grant(w,'neighbor','nadia'));self.assertEqual(w['positions']['nadia'],'workshop');self.assertLess(w['material_objects'][obj]['condition'],.56)
                # Actual material transfer and care are separate operations. Child
                # does not magically move with the object or the human.
                self.assertEqual(do(r,'neighbor','CARRY_OBJECT','home',obj)['status'],'PERFORMED');self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'workshop');self.assertEqual(do(r,'mother','MOVE',obj='workshop')['status'],'PERFORMED');self.assertEqual(act(r,'mother','BUY_HOUSEHOLD_FOOD')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','home')['status'],'PERFORMED');self.assertEqual(act(r,'mother','DELIVER_HOUSEHOLD_FOOD')['status'],'PERFORMED');self.assertEqual(do(r,'mother','FEED','nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(ordinary_object_state(w,w['material_objects'][obj])['marks'],[['circle','wave'],['dot']]);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED');n.contribute('later-look','LOOK',target_object_ref=obj);s=canonical(n.private_surface(n.new_private_profile(),command='look',target=obj));self.assertIn('dot',s);self.assertNotIn('wave',s);self.assertNotIn(SECRET,s)
                self.assertEqual(do(r,'nadia','INSPECT',obj=obj)['status'],'PERFORMED');w=r.ledger.world()[1];inspect=[c for c in w['cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')=='nadia'][-1];self.assertEqual(inspect['material_surface_features']['mark_1'],'dot');self.assertEqual(inspect['private_to'],'nadia')
                self.assertEqual(w['material_objects'][obj]['maker'],'father');self.assertEqual(w['material_objects'][obj]['owner'],'workshop_steward');self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_missing_form_no_phantom_or_forged_portable_artifact(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=world_with_forms();r.ledger.initialize(w,people)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj='missing')['status'],'BLOCKED');self.assertFalse(r.ledger.world()[1]['material_objects'])
                self.assertEqual(do(r,'neighbor','MAKE_OBJECT',obj=FORM)['status'],'BLOCKED');self.assertFalse(r.ledger.world()[1]['material_objects'])
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');obj=produced(r);w=r.ledger.world()[1]
                for mode in ('claim','event','labor','form','origin','handling'):
                    bad=deepcopy(w);o=bad['material_objects'][obj]
                    if mode=='claim':bad['material_claims']=[]
                    elif mode=='event':bad['public_history']=[e for e in bad['public_history'] if e.get('worked_material_object_ref')!=obj]
                    elif mode=='labor':o['objective_labor_history']=[]
                    elif mode=='form':bad['sites']['workshop']['ordinary_product_forms'][FORM]['faces'][0]['hue']='green'
                    elif mode=='origin':o.pop('ordinary_product_origin')
                    else:o.pop('ordinary_handling')
                    with self.subTest(mode=mode),self.assertRaises(ValueError):material_objects_present(bad,'workshop')
                self.assertEqual(do(r,'father','OFFER_ARTIFACT_LOAN','neighbor',obj)['status'],'BLOCKED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
