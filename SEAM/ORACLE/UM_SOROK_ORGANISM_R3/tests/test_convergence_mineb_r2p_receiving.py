"""R2p: actual shared-home meal reentry and later generativity."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from test_convergence_mineb_r2m_receiving import (
    ReciprocalValuationReceiving as _Prior, HERE, FIXTURE, RECURSION, RECURSION_SHA)

class MineBMealReceiving(unittest.TestCase):
    court = _Prior.court

    def test_actual_entrance(self):
        rows=self.court("mineb_meal_entrance_court.py",22)
        self.assertEqual(rows["intact"],[True,True])
        self.assertEqual(rows["fatigue"],[True,False])
        actual=rows["actual_decline_then_cold_meal"]
        self.assertEqual(actual["food_before"]-actual["food_after"],1)
        self.assertTrue(actual["project_free"])
        self.assertTrue(actual["prior_requested_not_elected"])

    def test_matched_long_history(self):
        outcomes={}
        with TemporaryDirectory() as d:
            for arm in ("accept","decline"):
                with self.subTest(arm=arm),patch.dict(os.environ,{"MINEB_MEAL_ARM":arm}):
                    rows=self.court("mineb_long_meal_court.py",1,HERE/"mineb_deep12_maintained.py",RECURSION,RECURSION_SHA,FIXTURE,Path(d)/(arm+".json"))
                    row=rows[0];outcomes[arm]=row
                    self.assertEqual(row["arm"],arm)
                    self.assertTrue(row["original_pair_unchanged"])
                    self.assertEqual(row["formed"],arm=="accept")
                    self.assertEqual(row["cold"],"EAT" if arm=="accept" else "WAIT")
                    self.assertEqual(row["food_before_cold"]-row["food_after_cold"],int(arm=="accept"))
                    self.assertEqual(len(row["cuts"]),12 if arm=="accept" else 0)
            self.assertEqual(set(outcomes),{"accept","decline"})
            for field in ("state12","before_meal","after_meal"):
                self.assertEqual(outcomes["accept"][field],outcomes["decline"][field])

del _Prior
