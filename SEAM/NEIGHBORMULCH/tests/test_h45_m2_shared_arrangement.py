"""Finite shared ordinary material space and independent contributors."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_objects import ordinary_arrangement,ordinary_layout,ordinary_object_options
from um_sorok_organism.types import canonical
from test_h43_m2_produced_cultural_life import world_with_forms,geometry,do,produced,FORM,SECRET
from test_h37_m2_food_production_household import semantic


def finite_habitat():
    w,people=world_with_forms();w['sites']['workshop']['stock']=16
    w['sites']['workshop']['ordinary_surface_limits']={'bench':2,'ledge':2}
    w['sites']['home']['ordinary_surface_limits']={'table':2,'shelf':2}
    return w,people

class SharedArrangement(unittest.TestCase):
    def test_actual_production_competing_placement_independent_marks_and_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}));w,people=finite_habitat();r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
            try:
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');first=produced(r)
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');second=produced(r)
                stock=r.ledger.world()[1]['sites']['workshop']['stock'];self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'BLOCKED');self.assertEqual(r.ledger.world()[1]['sites']['workshop']['stock'],stock)
                n.contribute('enter','MOVE',destination='workshop');self.assertEqual(n.contribute('place','PLACE_OBJECT',target_object_ref=first,destination='ledge')['status'],'PERFORMED')
                self.assertEqual(do(r,'father','MAKE_OBJECT',obj=FORM)['status'],'PERFORMED');third=produced(r)
                # Both human and adult face the same physical contention.
                self.assertEqual(n.contribute('full','PLACE_OBJECT',target_object_ref=first,destination='bench')['status'],'BLOCKED');self.assertEqual(do(r,'neighbor','PLACE_OBJECT','bench',first)['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertNotIn(('PLACE_OBJECT','bench'),ordinary_object_options(w,w['material_objects'][first],'neighbor','workshop'))
                self.assertEqual(do(r,'neighbor','PLACE_OBJECT','ledge',third)['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','TURN_OBJECT',obj=third)['status'],'PERFORMED');self.assertEqual(n.contribute('mark','MARK_OBJECT',target_object_ref=first,destination='wave')['status'],'PERFORMED')
                w=r.ledger.world()[1];a=ordinary_arrangement(w,w['material_objects'][first],close=True);self.assertEqual(a,{'visible_count':2,'feature_counts':{'contour:round':2,'hue:blue':1,'hue:red':1,'marked:yes':1}})
                n.contribute('look','LOOK',target_object_ref=first);view=canonical(n.private_surface(n.new_private_profile(),command='look',target=first));self.assertIn('Visible arrangement: 2 objects',view);self.assertNotIn(SECRET,view)
                self.assertEqual(do(r,'neighbor','INSPECT',obj=third)['status'],'PERFORMED');sign=[c for c in r.ledger.world()[1]['cues'] if c.get('kind')=='performed_inspect' and c.get('source_actor')=='neighbor'][-1];self.assertEqual(sign['ordinary_material_arrangement'],a);self.assertEqual(sign['private_to'],'neighbor')
                dep=n.contribute('leave','LEAVE');self.assertEqual(do(r,'neighbor','CARRY_OBJECT','home',third)['status'],'PERFORMED');r.background(10,processes=[]);w=r.ledger.world()[1];self.assertEqual(ordinary_arrangement(w,w['material_objects'][first])['visible_count'],1);self.assertEqual(ordinary_arrangement(w,w['material_objects'][third])['visible_count'],1);self.assertTrue(r.verify()['valid'])
                bad=deepcopy(w);bad['sites']['workshop']['ordinary_surface_limits']['ledge']=1
                # Current occupation fits, but original actual two-object placement cannot be retroactively accepted.
                with self.assertRaisesRegex(ValueError,'ORDINARY_LAYOUT_CAPACITY_EXCEEDED'):ordinary_layout(bad)
                bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('ordinary_object_act_ref')!=w['material_objects'][third]['ordinary_handling_history'][-1]['id']]
                with self.assertRaises(ValueError):ordinary_layout(bad)
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                n.contribute('return','MOVE',destination='workshop');n.contribute('look-return','LOOK',target_object_ref=first);view=canonical(n.private_surface(n.new_private_profile(),command='look',target=first));self.assertIn('Visible arrangement: 1 objects',view);self.assertNotIn(SECRET,view);self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
