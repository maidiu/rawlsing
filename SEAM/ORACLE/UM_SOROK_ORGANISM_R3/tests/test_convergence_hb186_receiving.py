"""Native fleet receiving: exact archived witness scripts on the joined owner.

These are controlled sourcefree histories, not a claim of human adequacy.
Run each independent court on the actual imported runtime and preserve its
failure and output. No provider calls or fabricated world receipts.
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


class FleetHistoricalReceiving(unittest.TestCase):
    def court(self,name,*args,expected):
        command=[sys.executable,"-B"]
        if sys.flags.optimize:
            command.append("-O" if sys.flags.optimize==1 else "-OO")
        command.extend([str(HERE/name),*map(str,args)])
        env=dict(os.environ)
        env["PYTHONPATH"]=os.pathsep.join([str(OWNER),str(HERE),env.get("PYTHONPATH","")])
        result=subprocess.run(command,cwd=OWNER,env=env,text=True,
                              capture_output=True,timeout=900)
        self.assertEqual(result.returncode,0,result.stdout+"\n"+result.stderr)
        rows=json.loads(result.stdout)
        self.assertEqual(len(rows),expected)
        print(name, "cases",len(rows),"sha256",
              hashlib.sha256(result.stdout.encode()).hexdigest(),flush=True)
        return rows

    def test_material_pressure_and_actual_valuation(self):
        fixture=HERE/"test_ag104r_remunerated_cultural_course.py"
        self.court("hb182_course_reconstitution.py",fixture,expected=10)
        self.court("a_hb182_admission_capture_probe.py",fixture,expected=1)

    def test_relation_qualified_self_and_replay(self):
        self.court("hb183_related_native.py",expected=8)
        self.court("a_hb183_admission_capture_probe.py",expected=1)

    def test_ordinary_acoustic_receipts_and_acquired_continuation(self):
        self.court("hb184_sound_receipt.py",expected=5)
        self.court("hb186_received_course.py",expected=8)

    def test_successive_typed_self_reentry(self):
        for mode in ("typed","decline","generic","requested","forged","missingissuer","capture"):
            with self.subTest(mode=mode):
                self.court("a_related_self_reentry_probe.py",mode,expected=1)


if __name__=="__main__":
    unittest.main()
