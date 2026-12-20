"""Production, title, use, payment and subsequent ordinary experience stay distinct."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_succession import POLICY,title_state,OFFER,ACCEPT,DECLINE,WITHDRAW
from um_sorok_organism.material_objects import ordinary_object_state,material_objects_present
from um_sorok_organism.types import canonical
from test_h43_m2_produced_cultural_life import world_with_forms,geometry,produced,FORM,SECRET
from test_h42_m2_dependent_care import do
from test_h37_m2_food_production_household import semantic,wage_source
from test_h40_m2_household_reproduction import act


def fixture(price=.25):
    w,people=world_with_forms();w['accounts']['neighbor']=.5;w['accounts']['mother']=0.;w['accounts']['father']=0.
    w['ordinary_title_charters']={FORM:{'id':'tablet-sale','policy':POLICY,'source_ref':'authored-title-rule',
       'initial_owner':'workshop_steward','delegates':['father'],'buyers':['mother','neighbor','father'],
       'common_users':['nadia','visitor'],'price':price,'offer_ticks':3}}
    return w,people

class TitleSuccession(unittest.TestCase):
    def test_paid_actual_circulation_across_absence_and_material_life(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=fixture();r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');ref=produced(r);opening=r.ledger.world()[1]
                self.assertEqual(do(r,'father','MARK_OBJECT','circle',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','TURN_OBJECT',obj=ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED')
                self.assertEqual(title_state(r.ledger.world()[1],r.ledger.world()[1]['material_objects'][ref])['owner'],'workshop_steward')
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'PERFORMED');w=r.ledger.world()[1]
                self.assertEqual(w['accounts']['neighbor'],.25);self.assertEqual(w['accounts']['workshop_steward'],opening['accounts']['workshop_steward']+.25)
                self.assertEqual(w['material_objects'][ref]['owner'],'neighbor');self.assertEqual(w['material_objects'][ref]['ordinary_product_origin']['owner'],'workshop_steward')
                self.assertEqual(do(r,'father','TURN_OBJECT',obj=ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor','CARRY_OBJECT','home',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor',OFFER,'mother',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'mother',ACCEPT,'neighbor',ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'mother',DECLINE,'neighbor',ref)['status'],'PERFORMED')
                geometry(n,people);self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');n.contribute('look','LOOK',target_object_ref=ref)
                s=canonical(n.private_surface(n.new_private_profile(),command='look',target=ref));self.assertIn('circle',s);self.assertNotIn(SECRET,s);self.assertNotIn('authored-title-rule',s)
                self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=ref,destination='wave')['status'],'PERFORMED')
                dep=n.contribute('leave','LEAVE');self.assertEqual(do(r,'father','REST')['status'],'PERFORMED');self.assertEqual(do(r,'father','WORK')['status'],'PERFORMED');self.assertEqual(do(r,'father','MOVE',obj='home')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor',OFFER,'father',ref)['status'],'PERFORMED');self.assertEqual(do(r,'father',ACCEPT,'neighbor',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','TURN_OBJECT',obj=ref)['status'],'BLOCKED');self.assertEqual(do(r,'father','TURN_OBJECT',obj=ref)['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['father'],0.);self.assertEqual(w['accounts']['neighbor'],.5)
                self.assertEqual(w['material_objects'][ref]['owner'],'father');self.assertEqual(w['material_objects'][ref]['maker'],'father');self.assertEqual(w['material_objects'][ref]['ordinary_product_origin']['owner'],'workshop_steward')
                pub=deepcopy(w['public_history']);human=deepcopy(w['neighbor_user_events']);end=w['clock']+12
                result=n.continue_absent_life_until(dep['event_ref'],end,period_processes=[],max_segments=80,historical_cadence={'cadence_origin':w['clock'],'ordinary_span':30,'detail_beats':1})
                self.assertEqual(result['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1]
                self.assertEqual(w['public_history'],pub);self.assertEqual(w['neighbor_user_events'],human);self.assertLess(w['material_objects'][ref]['condition'],.56)
                self.assertEqual(ordinary_object_state(w,w['material_objects'][ref])['marks'][0],['circle','wave'])
                for defect in ('event','claim','history','title','charter'):
                    bad=deepcopy(w);obj=bad['material_objects'][ref]
                    if defect=='event':bad['public_history']=[x for x in bad['public_history'] if x.get('ordinary_title_act_ref')!=obj['ordinary_title_history'][1]['id']]
                    elif defect=='claim':bad['material_claims']=[x for x in bad['material_claims'] if x.get('title_act')!=obj['ordinary_title_history'][1]]
                    elif defect=='history':obj['ordinary_title_history'].pop(1)
                    elif defect=='title':obj['owner']='mother'
                    else:bad['ordinary_title_charters'][FORM]['price']=0
                    with self.subTest(defect=defect),self.assertRaises(ValueError):material_objects_present(bad,'home')
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);n.contribute('return','MOVE',destination='home');n.contribute('new-look','LOOK',target_object_ref=ref)
                s=canonical(n.private_surface(n.new_private_profile(),command='look',target=ref));self.assertIn('striped',s);self.assertNotIn('authored-title-rule',s);self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_expiry_withdrawal_and_gift_without_title_by_presence(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,people=fixture(0);r.ledger.initialize(w,people);total=sum(w['accounts'].values());do(r,'father','MAKE_OBJECT',obj=FORM);ref=produced(r)
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED');self.assertEqual(do(r,'father',WITHDRAW,'neighbor',ref)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED');r.background(4,[]);self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'PERFORMED');w=r.ledger.world()[1];self.assertEqual(w['material_objects'][ref]['owner'],'neighbor');self.assertAlmostEqual(sum(w['accounts'].values()),total);self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
