"""Execute the controlled actual NEIGHBOR contribution on the same source tree."""
from pathlib import Path
import os,subprocess,sys,unittest
ROOT=Path(__file__).resolve().parents[4]
class ActualNeighborMaterialCourt(unittest.TestCase):
    def test_actual_neighbor_material_course(self):
        env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
        paths=[ROOT/'SEAM/ORACLE/UM_SOROK_ORGANISM_R3',ROOT/'SEAM/ORACLE/UM_SOROK_ORGANISM_R3/tests',ROOT/'SEAM/NEIGHBORMULCH/tests',
            ROOT/'SEAM/NEIGHBORMULCH',ROOT/'WORKER_RETURNS/SOROK-P6-ONE-LIVING-HOUSE-R1']
        env['PYTHONPATH']=os.pathsep.join(map(str,paths))
        for flags in ([],['-O']):
            x=subprocess.run([sys.executable,*flags,'-m','unittest','-v','test_h161_authored_material_cultural_course'],
                cwd=ROOT,env=env,text=True,capture_output=True,timeout=180)
            print('H161_ACTUAL_NEIGHBOR_COURT',{'optimized':bool(flags),'returncode':x.returncode},flush=True)
            print((x.stdout+x.stderr)[-10000:],flush=True)
            self.assertEqual(x.returncode,0,(x.stdout+x.stderr)[-10000:])
