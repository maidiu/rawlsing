"""Receive HARMONIZER-A AG15 at its attributed exact H31 candidate scope."""
import tempfile
import unittest
from pathlib import Path
from h32_ag15_probe import arm,req

class HistoricallySituatedInvitation(unittest.TestCase):
    def test_ag15_independent_object_other_recruitment(self):
        with tempfile.TemporaryDirectory() as d:
            out=[arm(Path(d)/f'{i}.db',*a) for i,a in enumerate([
                (True,True,'MAKE_SPACE','qualified','alternate'),
                (True,True,'MAKE_SPACE','qualified','original'),
                (True,True,'MAKE_SPACE','qualified','abstain'),
                (True,True,'REFUSE','qualified','alternate'),
                (True,True,'MAKE_SPACE','qualified','alternate','boarder'),
                (True,True,'MAKE_SPACE','qualified','alternate','teacher','alternate'),
                (True,True,'MAKE_SPACE','qualified','alternate','teacher','original')])]
        req(len({q['pre_repair_world_sha256'] for q in out[:5]})==1,'matched world before repair')
        req(all(q['pre_repair_body']==out[0]['pre_repair_body'] for q in out[:5]),'matched adult body before repair')
        req(out[-2]['preinvite_world_sha256']==out[-1]['preinvite_world_sha256'] and out[-2]['preinvite_body']==out[-1]['preinvite_body'],'matched world/body before invitation')
