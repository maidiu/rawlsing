"""HA LXIV: particular material work is not a generic operation label.
Reader-level contrasts complement H285's actual recurrent-period fixture.
"""
from copy import deepcopy
import unittest
from um_sorok_organism.historical_routine_reorganization import (
    _course_for_exercise, _realized_course)


class StockMethodIdentity(unittest.TestCase):
    def test_same_project_site_operation_different_material_relation(self):
        base={'actor':'a','project_ref':'p','operation':'WORK',
              'location':'workshop','admitted_clock':1,'through_clock':90}
        wage={**base,'id':'wage'}
        stock={**base,'id':'stock','controllerless_work_anchor':True}
        a={'id':'a','projects':[{'id':'p','recurrent_routines':[wage,stock]}]}
        exercise={'project_ref':'p','operation':'WORK','location':'workshop'}
        self.assertEqual(_course_for_exercise(a,exercise,20),wage)
        self.assertEqual(_course_for_exercise(a,{**exercise,'controllerless_work_anchor':True},20),stock)
        a['projects'][0]['recurrent_routines']=[wage]
        self.assertIsNone(_course_for_exercise(a,{**exercise,'controllerless_work_anchor':True},20))
        a['projects'][0]['recurrent_routines']=[stock]
        self.assertIsNone(_course_for_exercise(a,exercise,20))
        a['projects'][0]['recurrent_routines']=[stock,deepcopy(stock)]
        self.assertIsNone(_course_for_exercise(a,{**exercise,'controllerless_work_anchor':True},20))

    def test_positive_productive_course_not_zero_or_forged_numeric_value(self):
        r={'operation':'WORK','controllerless_work_anchor':True}
        q={'coverage':'AGGREGATE_MODELED','own_modeled_hours':2.,
           'own_aggregate_effect_refs':['stock-result'],'own_stock_production_model':.25}
        self.assertTrue(_realized_course({'id':'a'},r,q))
        for n in (0.,-1.,None,True,float('inf'),float('nan'),'1'):
            with self.subTest(n=n):
                self.assertFalse(_realized_course({'id':'a'},r,{**q,'own_stock_production_model':n}))
        self.assertFalse(_realized_course({'id':'a'},r,{**q,'own_aggregate_effect_refs':[]}))
        self.assertTrue(_realized_course({'id':'a'},{'operation':'WORK'},q))
