"""MINE-B controlled actual history courts; no external inference."""
import os
from pathlib import Path
import subprocess
import sys
import unittest
ROOT=Path(__file__).resolve().parent.parent
class MineBReceiving(unittest.TestCase):
    def run_court(self,script,*args):
        cmd=[sys.executable,"-B"]
        if sys.flags.optimize:cmd.append("-O" if sys.flags.optimize==1 else "-OO")
        cmd += [str(ROOT/"tests"/script),*args]
        env=dict(os.environ)
        env["PYTHONPATH"]=os.pathsep.join([str(ROOT),str(ROOT/"tests"),str(ROOT.parent.parent/"NEIGHBORMULCH"),str(ROOT.parent.parent/"NEIGHBORMULCH"/"tests"),env.get("PYTHONPATH","")])
        r=subprocess.run(cmd,cwd=ROOT,env=env,text=True,capture_output=True,timeout=900)
        self.assertEqual(r.returncode,0,r.stdout+"\n"+r.stderr)
        print(r.stdout,flush=True)
    def test_plural_care(self):
        self.run_court("h25_joint_court.py","adapted")
    def test_later_statement_rest(self):
        self.run_court("statement_later_court_r2.py","adapted")
    def test_later_statement_practice(self):
        self.run_court("statement_later_court_r2.py","adapted","practice")
    def test_later_statement_replay(self):
        self.run_court("statement_later_court_r2.py","adapted","tape")
