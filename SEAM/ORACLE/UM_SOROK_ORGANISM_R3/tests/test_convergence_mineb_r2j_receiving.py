"""Exact MINE-B R2h single-life, R2i dual revision and R2j generativity witnesses.

The underlying native source is the incumbent composite, not the detached
author cut. No provider calls; exercise actual controlled histories.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
OWNER=HERE.parent
FIXTURE=HERE/"test_ag104r_remunerated_cultural_course.py"

class MineBRecursiveReceiving(unittest.TestCase):
    def court(self,name,expected,*args):
        command=[sys.executable,"-B"]
        if sys.flags.optimize:
            command.append("-O" if sys.flags.optimize==1 else "-OO")
        command.extend([str(HERE/name),*map(str,args)])
        env=dict(os.environ)
        env["PYTHONPATH"]=os.pathsep.join([str(OWNER),str(HERE),env.get("PYTHONPATH","")])
        r=subprocess.run(command,cwd=OWNER,env=env,text=True,capture_output=True,timeout=900)
        self.assertEqual(r.returncode,0,r.stdout+"\n"+r.stderr)
        rows=json.loads(r.stdout)
        self.assertEqual(len(rows),expected)
        print(name,"cases",len(rows),"sha256",hashlib.sha256(r.stdout.encode()).hexdigest(),flush=True)
        return rows

    def test_one_life(self):
        rows=self.court("mineb_one_life_court.py",5)
        self.assertEqual({r["mode"]:r["cold"] for r in rows},
            {"accept":"REST","decline":"WAIT","unexercised":"WAIT","requested_rest":"WAIT","requested_care":"WAIT"})

    def test_dual_carrier(self):
        self.court("mineb_dual_carrier_court.py",7,FIXTURE)

    def test_revised_affect_generativity(self):
        rows=self.court("mineb_revised_affect_court.py",9,FIXTURE,"adapted")
        self.assertEqual({r["arm"] for r in rows if r["formed"]},
            {"paid","both","reverse","repeat","unpaid_exercise"})
