"""Owner-ledger compatibility preflight; no live provider or survey source."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from preflight_successor_checkpoint import preflight_checkpoint,_file_digest


class SuccessorPreflight(unittest.TestCase):
    def test_frozen_copy_and_ancestry_guards(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'frozen.sqlite'
            r=ConstitutiveRuntime(path)
            try:
                r.ledger.initialize(blank_world(),[adult('a','A')])
                audit=r.verify()
            finally:r.close()
            before=path.read_bytes()
            kw=dict(checkpoint_sha256=_file_digest(path),last_hash=audit['last_hash'],
                    events=audit['events'],seals=audit['source_seals_verified'])
            q=preflight_checkpoint(path,**kw)
            self.assertEqual(q['status'],'READ_ONLY_SUCCESSOR_PROJECTION_VERIFIED')
            self.assertEqual(q['actor_count'],1)
            self.assertEqual(path.read_bytes(),before)
            for change in ({'events':kw['events']+1},{'last_hash':'0'*64},
                           {'checkpoint_sha256':'0'*64},{'days':0}):
                with self.assertRaises(ValueError):preflight_checkpoint(path,**{**kw,**change})
            wal=Path(str(path)+'-wal');wal.touch()
            try:
                with self.assertRaisesRegex(ValueError,'CHECKPOINT_NOT_CLOSED_SINGLE_FILE'):
                    preflight_checkpoint(path,**kw)
            finally:wal.unlink()
            self.assertEqual(path.read_bytes(),before)


if __name__=='__main__':unittest.main()
