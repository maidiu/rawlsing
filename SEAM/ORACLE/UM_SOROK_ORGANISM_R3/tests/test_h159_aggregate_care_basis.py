"""H159: preserve actual personally undergone aggregate care magnitudes.
World effects, personal registration, and a recognized Other stay distinct."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from tests.test_h122_open_ordinary_life import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_life import (LIVED_COURSE_POLICY,actor_local_period_basis,
    read_actor_lived_course)

class AggregateCareBasis(unittest.TestCase):
    def test_actual_matched_material_exposure_and_own_receipt(self):
        with TemporaryDirectory() as d:
            for stock in (True,False):
                db=Path(d)/str(stock)
                svc=ValidatingSemanticService(CallbackLLMProvider(model))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,a=family(include_sibling=True)
                    w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    w['sites']['home']['food']=6 if stock else 0
                    w['positions'].clear()  # ledger owns initial registration
                    r.ledger.initialize(w,list(a.values()))
                    processes=[]
                    for giver,recipient in (('mother','nadia'),('father','sibling')):
                        q=r.register_historical_routine_source({'kind':'QUALIFIED_MATERIAL_FEEDING',
                            'actor':giver,'location':'home','start_clock':0,'end_clock':3,
                            'max_hours_per_active_day':2,'description':'modeled provision'})
                        processes.append({'kind':'QUALIFIED_MATERIAL_FEEDING','actor':giver,
                            'recipient':recipient,'location':'home','source_ref':q['source_ref'],
                            'supply_origin':'SHARED_SITE_FOOD','food_units_per_active_day':1,
                            'hours_per_active_day':2,'provisional_exposure_fraction':1.0})
                    period=r.background(3,processes)['period'];ref=period['id']
                    w=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                    basis=actor_local_period_basis(w,n,ref)
                    rows=basis['qualified_personal_aggregate_care']
                    self.assertEqual(bool(rows),stock)
                    if stock:
                        self.assertEqual(len(rows),1)
                        own=n['undergone_care_periods'][0]
                        self.assertEqual(rows[0]['receipt_ref'],own['id'])
                        self.assertEqual(rows[0]['aggregate_modeled_nutrition_gain'],own['aggregate_modeled_nutrition_gain'])
                        self.assertEqual(rows[0]['aggregate_modeled_care_hours'],own['aggregate_modeled_care_hours'])
                        for mode in ('duplicate','foreign_location','invented_memory','bool_magnitude'):
                            bad=deepcopy(n);q=bad['undergone_care_periods'][0]
                            if mode=='duplicate':bad['undergone_care_periods'].append(deepcopy(q))
                            if mode=='foreign_location':q['location']='workshop'
                            if mode=='invented_memory':q['conscious_memories_of_each_episode']='REMEMBERED'
                            if mode=='bool_magnitude':q['aggregate_modeled_care_hours']=True
                            self.assertEqual(actor_local_period_basis(w,bad,ref)['qualified_personal_aggregate_care'],[])
                        self.assertNotIn('caregiver_ref',rows[0])
                        self.assertNotIn('source_ref',rows[0])
                    course=read_actor_lived_course(r.ledger,'nadia',0,3)
                    self.assertEqual(course['timeline'][0]['qualified_personal_aggregate_care'],rows)
                    other=actor_local_period_basis(w,r.ledger.actor('sibling')[1],ref)
                    self.assertFalse(set(basis['qualified_personal_aggregate_receipt_refs'])&
                                     set(other['qualified_personal_aggregate_receipt_refs']))
                    self.assertFalse(n['co_regulation_orientations'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:self.assertEqual(read_actor_lived_course(r.ledger,'nadia',0,3),course)
                finally:r.close()
