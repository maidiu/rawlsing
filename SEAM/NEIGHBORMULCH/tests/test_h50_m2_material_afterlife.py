"""Actual irreversible material loss, finite reuse, and historical continuity."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter,_public_material_projection
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_afterlife import POLICY,RECYCLE,EXPIRE,terminal_state,next_boundary
from um_sorok_organism.material_objects import ordinary_object_state,ordinary_surface_room,material_objects_present
from um_sorok_organism.material_succession import OFFER,ACCEPT,use_authorized
from um_sorok_organism.types import canonical
from test_h49_m2_title_succession import fixture
from test_h43_m2_produced_cultural_life import geometry,produced,FORM
from test_h42_m2_dependent_care import do
from test_h37_m2_food_production_household import semantic,wage_source


def lifecycle_fixture(ticks=20):
    w,people=fixture(0);w['ordinary_product_lifecycle_charters']={FORM:{'id':'tablet-lifecycle','source_ref':'private-material-lifecycle','policy':POLICY,'service_ticks':ticks,'recovery_sites':{'workshop':{'controller':'workshop_steward','participants':['father','neighbor']}},'recovered_units':1}}
    w['sites']['workshop']['ordinary_surface_limits']={'bench':1,'ledge':1}
    w['sites']['workshop']['stock']=3
    return w,people

class MaterialAfterlife(unittest.TestCase):
    def test_owned_recycling_releases_capacity_for_new_production(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,p=lifecycle_fixture();r.ledger.initialize(w,p)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');ref=produced(r)
                self.assertEqual(do(r,'father','MARK_OBJECT','circle',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'father',RECYCLE,obj=ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'father',RECYCLE,obj=ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'BLOCKED')
                self.assertEqual(do(r,'neighbor',RECYCLE,obj=ref)['status'],'PERFORMED');w=r.ledger.world()[1];old=w['material_objects'][ref];terminal=terminal_state(w,old)
                self.assertEqual(terminal['recovered_units'],1);self.assertEqual(w['sites']['workshop']['stock'],2)
                self.assertEqual(terminal['owner'],'neighbor');self.assertFalse(old['visible']);self.assertEqual(old['maker'],'father');self.assertEqual(ordinary_object_state(w,old)['marks'][0],['circle'])
                self.assertTrue(use_authorized(w,old,'father',through=2));self.assertFalse(use_authorized(w,old,'neighbor'));self.assertTrue(ordinary_surface_room(w,'workshop','bench'))
                self.assertEqual(do(r,'neighbor',RECYCLE,obj=ref)['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','REPAIR',obj=ref)['status'],'BLOCKED')
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');new=produced(r);w=r.ledger.world()[1]
                self.assertNotEqual(new,ref);self.assertEqual(w['sites']['workshop']['stock'],0);self.assertEqual([o['id'] for o in material_objects_present(w,'workshop')],[new]);self.assertFalse(ordinary_surface_room(w,'workshop','bench'))
                self.assertEqual(ordinary_object_state(w,w['material_objects'][ref])['marks'][0],['circle']);self.assertNotIn(ref,_public_material_projection(w,'workshop'))
                for defect in ('receipt','visibility','claim','event','charter'):
                    bad=deepcopy(w);o=bad['material_objects'][ref]
                    if defect=='receipt':o.pop('ordinary_terminal_record')
                    elif defect=='visibility':o['visible']=True
                    elif defect=='claim':bad['material_claims']=[x for x in bad['material_claims'] if x.get('kind')!='ORDINARY_PRODUCT_RECOVERY']
                    elif defect=='event':bad['public_history']=[x for x in bad['public_history'] if x.get('ordinary_terminal_ref')!=terminal['id']]
                    else:bad['ordinary_product_lifecycle_charters'][FORM]['service_ticks']=40
                    with self.subTest(defect=defect),self.assertRaises(ValueError):material_objects_present(bad,'workshop')
                from um_sorok_organism.material_conjunction import _material_condition
                self.assertEqual(_material_condition(w,'workshop',{'kind':'MATERIAL_OBJECT_CONDITION','object_ref':ref,'minimum_condition':0.1})[0],'NOT_MET')
                self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);r.close()
    def test_independent_expiry_during_absence_no_phantom_loss_event(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,p=lifecycle_fixture(12);r.ledger.initialize(w,p);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');ref=produced(r);due=r.ledger.world()[1]['clock']+12
                geometry(n,p);self.assertEqual(n.contribute('entry','MOVE',destination='workshop')['status'],'PERFORMED');n.contribute('look','LOOK',target_object_ref=ref)
                self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=ref,destination='wave')['status'],'PERFORMED')
                dep=n.contribute('leave','LEAVE');start=r.ledger.world()[1]['clock'];w=r.ledger.world()[1];self.assertEqual(next_boundary(w,100)['at'],due)
                before=r.ledger.world()
                with self.assertRaisesRegex(ValueError,'SPLIT_AT_PRODUCT_LIFE_BOUNDARY'):r.background(due-start+1,[])
                self.assertEqual(r.ledger.world(),before)
                pub=deepcopy(w['public_history']);human=deepcopy(w['neighbor_user_events']);stock=w['sites']['workshop']['stock']
                result=n.continue_absent_life_until(dep['event_ref'],due+5,period_processes=[],max_segments=40,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1});self.assertEqual(result['status'],'AT_OR_PAST_ABSENCE_TARGET')
                w=r.ledger.world()[1];o=w['material_objects'][ref];terminal=terminal_state(w,o);self.assertEqual(terminal['operation'],EXPIRE);self.assertEqual(terminal['clock'],due);self.assertIsNone(terminal['actor']);self.assertEqual(w['sites']['workshop']['stock'],stock);self.assertEqual(w['public_history'],pub);self.assertEqual(w['neighbor_user_events'],human);self.assertEqual(o['objective_condition_history'][-1]['end_clock'],due)
                self.assertTrue(any(terminal['id'] in p.get('ordinary_product_terminal_refs',[]) for p in w['historical_periods']));self.assertEqual(ordinary_object_state(w,o)['marks'][0],['wave']);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);n.contribute('return','MOVE',destination='workshop');w=r.ledger.world()[1];self.assertNotIn(ref,_public_material_projection(w,'workshop'));self.assertNotIn('private-material-lifecycle',canonical(n.private_surface(n.new_private_profile())))
                self.assertNotEqual(do(r,'father','INSPECT',obj=ref)['status'],'PERFORMED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_independent_expiry_closes_same_boundary_title_and_gate(self):
        from um_sorok_organism.material_conjunction import _material_condition
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,p=lifecycle_fixture(2);r.ledger.initialize(w,p)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');ref=produced(r)
                clause={'kind':'MATERIAL_OBJECT_CONDITION','object_ref':ref,'minimum_condition':.1}
                self.assertEqual(_material_condition(r.ledger.world()[1],'workshop',clause)[0],'MET')
                self.assertEqual(do(r,'father',OFFER,'neighbor',ref)['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor',ACCEPT,'father',ref)['status'],'PERFORMED')
                w=r.ledger.world()[1];terminal=terminal_state(w,w['material_objects'][ref]);self.assertEqual(terminal['owner'],'neighbor');self.assertEqual(terminal['clock'],3)
                self.assertEqual(_material_condition(w,'workshop',clause)[0],'NOT_MET');self.assertTrue(ordinary_surface_room(w,'workshop','bench'))
                self.assertEqual(do(r,'neighbor',RECYCLE,obj=ref)['status'],'BLOCKED');self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
