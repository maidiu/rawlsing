"""HA LXXVII: acquisition history can condition later solicitation.

Controlled actual reader court: material receipt ownership is supplied by
the incumbent qualified access port, not established by these fixtures.
"""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from um_sorok_organism.prospective_course_statement import (
    material_course_scope,material_course_acquisition_scope,material_course_affect_solicited)


def wage(source,due,paid):
    return {'source_ref':source,'operation':'WORK','status':'ELECTED_AND_ALLOCATED',
            'own_material_delivery':{'wage_due_sourcefree_model':due,'actual_paid_model':paid}}


def access(rows,actor='a',site='workshop',source='a',kind='performed_inspect'):
    return SimpleNamespace(actor=actor,location=site,cues=[{'source_actor':source,'kind':kind,
        'own_course_statement':{'actor':actor,'courses':rows}}])


class AcquisitionScope(unittest.TestCase):
    def test_equal_amount_different_received_history(self):
        complete=wage('course-a',5,5);partial=wage('course-a',10,5);other=wage('course-b',5,5)
        general=material_course_scope(complete,'workshop')
        scoped=material_course_acquisition_scope(complete,'workshop')
        self.assertEqual(complete['own_material_delivery']['actual_paid_model'],
                         partial['own_material_delivery']['actual_paid_model'])
        for row in (complete,partial,other):
            self.assertTrue(material_course_affect_solicited(general,access([row])))
        self.assertTrue(material_course_affect_solicited(scoped,access([complete])))
        self.assertFalse(material_course_affect_solicited(scoped,access([partial])))
        self.assertFalse(material_course_affect_solicited(scoped,access([other])))
        self.assertTrue(material_course_affect_solicited(scoped,access([wage('course-a',7,7)])))
        self.assertTrue(material_course_affect_solicited(scoped,access([partial,complete])))
        self.assertFalse(material_course_affect_solicited(scoped,access([partial,other])))
        self.assertTrue(material_course_affect_solicited(scoped,access([complete])))

    def test_other_material_owners_and_adverse_boundaries(self):
        for op,requested,actual in (
                ('BUY_FOOD','requested_food_units','purchased_food_units'),
                ('EAT','requested_food_units','consumed_food_units'),
                ('FEED','requested_food_units','consumed_food_units'),
                ('WORK','requested_stock_units','stock_units_produced')):
            def row(got):
                return {'source_ref':'r','operation':op,'status':'ELECTED_AND_ALLOCATED',
                        'own_material_delivery':{requested:4,actual:got}}
            for got,relation in ((0,'NONE_DELIVERED'),(2,'PARTIAL'),(4,'FULFILLED')):
                r=row(got);before=deepcopy(r);s=material_course_acquisition_scope(r,'workshop')
                self.assertEqual(s['acquisition_relation']['settlement_relation'],relation)
                self.assertTrue(material_course_affect_solicited(s,access([r])))
                self.assertFalse(material_course_affect_solicited(s,access([r],site='elsewhere')))
                self.assertFalse(material_course_affect_solicited(s,access([r],source='b')))
                self.assertFalse(material_course_affect_solicited(s,access([r],kind='coactor_present')))
                self.assertFalse(material_course_affect_solicited(s,access([])))
                self.assertEqual(before,r)
            for got in (-1,5,True,float('inf')):
                self.assertIsNone(material_course_acquisition_scope(row(got),'workshop'))
        r=wage('r',5,0)
        self.assertIsNone(material_course_acquisition_scope({**r,'source_ref':''},'workshop'))
        self.assertIsNone(material_course_acquisition_scope({**r,'status':'ELECTED_BUT_WITHHELD'},'workshop'))
        self.assertIsNone(material_course_acquisition_scope(wage('r',0,0),'workshop'))
