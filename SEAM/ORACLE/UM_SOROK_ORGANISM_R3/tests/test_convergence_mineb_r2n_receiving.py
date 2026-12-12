"""R2n selected historical reader and actual materially maintained history.

The archived exact-snapshot probes remain separate from this composite's
independently generated state. No synthetic revision or body mutation.
"""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from test_convergence_mineb_r2m_receiving import (
    ReciprocalValuationReceiving as _Prior, FIXTURE, RECURSION, RECURSION_SHA)

class MineBMaterialHistoryReceiving(unittest.TestCase):
    court = _Prior.court

    def test_twelve_actual_encounters_and_read_isolation(self):
        from um_sorok_organism import expectation_afterlife as e
        from um_sorok_organism.types import digest
        with TemporaryDirectory() as d:
            snapshot=Path(d)/"actor.json"
            rows=self.court("mineb_deep12_maintained.py",1,RECURSION,RECURSION_SHA,FIXTURE,snapshot)
            self.assertTrue(rows[0]["first_exercise_cut_restore"])
            self.assertEqual([x["count"] for x in rows[0]["history"]],list(range(3,13)))
            a=json.loads(snapshot.read_text())
            initial=digest(a)
            self.assertEqual(initial,rows[0]["state_digest"])
            rs=sorted([r for x in a["expectations"] for r in x.get("course_value_revisions",[])],key=lambda r:r["basis"]["clock"])
            self.assertEqual(len(rs),12)
            def carriers():
                return [(x,f) for x in a["expectations"] for f in x.get("affective_organizations",[]) if f.get("basis",{}).get("singing_course_context")]
            def view(c=None):
                return [e._course_revision_prefix(a,x,f,before_clock=c) for x,f in carriers()]
            def count(c=None):
                return sum(map(len,view(c)))
            full=view()
            self.assertEqual(count(),12)
            for i,r in enumerate(rs):
                c=r["basis"]["clock"]
                self.assertEqual((count(c),count(c+1)),(i,i+1))
            paths=a["evidence_paths"]
            for i,r in enumerate(rs[1:],1):
                event=r["basis"]["related_exercised_affect_use"]["event_ref"]
                a["evidence_paths"]=[x for x in paths if x["event"]!=event]
                self.assertEqual(count(),i)
                a["evidence_paths"]=paths
                self.assertEqual(view(),full)
            r=rs[4];event=r["basis"]["related_exercised_affect_use"]["event_ref"]
            path=next(x for x in paths if x["event"]==event)
            a["evidence_paths"]=paths+[deepcopy(path)]
            self.assertEqual(count(),4)
            a["evidence_paths"]=paths
            u=r["basis"]["related_exercised_affect_use"];old=u["as_of_clock"]
            u["as_of_clock"]=old+1
            self.assertEqual(count(),4)
            u["as_of_clock"]=old
            self.assertEqual(view(),full)
            self.assertIsNone(e._course_read_scope.get())
            original=e._course_pressure_receipt
            def fail(*args,**kwargs):raise RuntimeError("read interruption")
            e._course_pressure_receipt=fail
            try:
                with self.assertRaisesRegex(RuntimeError,"read interruption"):view()
            finally:e._course_pressure_receipt=original
            self.assertIsNone(e._course_read_scope.get())
            self.assertEqual(view(),full)
            self.assertEqual(digest(a),initial)

del _Prior
