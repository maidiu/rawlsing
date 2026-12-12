"""MINE-B R2k/l/m exact controlled histories on the continuing composite.

The original same-state profiler and cutoff probes retain their exact
detached snapshot lock; a changed joined snapshot is not that evidence.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE=Path(__file__).resolve().parent
OWNER=HERE.parent
FIXTURE=HERE/"test_ag104r_remunerated_cultural_course.py"
RECURSION=HERE/"mineb_reciprocal_recursion_court.py"
RECURSION_SHA="400c5a5a521b736f85bb1e07db778333b20441075bd7a9126166f7b721c3d561"

class ReciprocalValuationReceiving(unittest.TestCase):
    def court(self,name,expected,*args):
        cmd=[sys.executable,"-B"]
        if sys.flags.optimize:
            cmd.append("-O" if sys.flags.optimize==1 else "-OO")
        cmd.extend([str(HERE/name),*map(str,args)])
        env=dict(os.environ)
        env["PYTHONPATH"]=os.pathsep.join([str(OWNER),str(HERE),env.get("PYTHONPATH","")])
        r=subprocess.run(cmd,cwd=OWNER,env=env,text=True,capture_output=True,timeout=900)
        self.assertEqual(r.returncode,0,r.stdout+"\n"+r.stderr)
        data=json.loads(r.stdout)
        self.assertEqual(len(data),expected)
        print(name,"cases",len(data),"sha256",hashlib.sha256(r.stdout.encode()).hexdigest(),flush=True)
        return data

    def test_two_encounters(self):
        rows=self.court("mineb_reciprocal_valuation_court.py",6,FIXTURE,"adapted")
        self.assertEqual({r["arm"]:r["cold_during"] for r in rows if "cold_during" in r},
                         {"decline":"SING","ordinary":"WAIT","dependent":"WAIT","no_exercise":"SING"})

    def test_three_encounters(self):
        rows=self.court("mineb_reciprocal_recursion_court.py",3,FIXTURE,"adapted")
        self.assertEqual({r["arm"]:(r["third_cold"],r["wage"]) for r in rows},
                         {"third_dep":("WAIT",0.),"third_direct":("WAIT",0.),"third_decline":("SING",.25)})

    def test_further_formation(self):
        rows=self.court("mineb_reciprocal_descendant_court.py",5,FIXTURE,"adapted")
        self.assertEqual({r["arm"] for r in rows if r["formed"]},{"third_dep","third_direct"})
        self.assertTrue(all(r["cold"]==("REST" if r["formed"] else "WAIT") for r in rows))

    def test_six_encounters(self):
        with TemporaryDirectory() as d:
            snapshot=Path(d)/"actor.json"
            rows=self.court("mineb_deep_court.py",1,RECURSION,RECURSION_SHA,FIXTURE,snapshot)
            self.assertTrue(rows[0]["first_exercise_cut_restore"])
            self.assertEqual([x["count"] for x in rows[0]["history"]],[3,4,5,6])
            actor=json.loads(snapshot.read_text())
            from um_sorok_organism.types import digest
            self.assertEqual(digest(actor),rows[0]["state_digest"])
            # Exact same-state detached readers are meaningful only for that
            # exact actor; a changed composite is a separate comparison.
            from um_sorok_organism import expectation_afterlife as e
            from copy import deepcopy
            before=digest(actor)
            carriers=[(x,f) for x in actor["expectations"] for f in x.get("affective_organizations",[]) if f.get("basis",{}).get("singing_course_context")]
            self.assertEqual(sum(len(e._course_revision_prefix(actor,x,f)) for x,f in carriers),6)
            self.assertIsNone(e._course_read_scope.get())
            revs=sorted((r for x in actor["expectations"] for r in x.get("course_value_revisions",[])),key=lambda r:r["basis"]["clock"])
            for i,rev in enumerate(revs):
                clock=rev["basis"]["clock"]
                self.assertEqual(sum(len(e._course_revision_prefix(actor,x,f,before_clock=clock)) for x,f in carriers),i)
            self.assertEqual(digest(actor),before)
            paths=actor["evidence_paths"]
            event=revs[1]["basis"]["related_exercised_affect_use"]["event_ref"]
            actor["evidence_paths"]=[p for p in paths if p["event"]!=event]
            self.assertEqual(sum(len(e._course_revision_prefix(actor,x,f)) for x,f in carriers),1)
            actor["evidence_paths"]=paths
            self.assertEqual(sum(len(e._course_revision_prefix(actor,x,f)) for x,f in carriers),6)
            self.assertEqual(digest(actor),before)
            self.assertIsNone(e._course_read_scope.get())
