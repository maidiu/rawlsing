"""Actual native and explicit source paths, stronger world qualification, no raw-history rewrite."""
import tempfile,unittest
from pathlib import Path
from ag104r_native_aggregate_fixture import arm
class SharedAggregate(unittest.TestCase):
    def test_actual_native_and_explicit_ordinary_formation(self):
        with tempfile.TemporaryDirectory() as d:
            for mode,admit in [('native',True),('explicit_anchor',True),('native',False),('abstain',False)]:
                with self.subTest(mode=mode,admit=admit):
                    arm(Path(d)/f'{mode}-{admit}',mode,admit,False,'SITUATED_SIGN',True,True,True,True,True,True)
