"""Read-only successor preflight on a disposable copy of a frozen ledger.

No model, migration, historical rewrite, actor election or production grant.
Run from an independently pinned successor checkout. Do not publish private
checkpoint data; this report contains only digests, counts and source identity.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from um_sorok_organism.storage import ResearchLedger
from um_sorok_organism.prospective_course_selection import prospective_course_packet
from um_sorok_organism.types import digest

_TABLES = (('worlds','id'),('actors','id'),('events','seq'),
           ('source_seals','id'),('constraints','id'))


def _file_digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def _frozen(path,expected):
    if not path.is_file() or any(Path(str(path)+s).exists() for s in ('-wal','-shm','-journal')):
        raise ValueError('CHECKPOINT_NOT_CLOSED_SINGLE_FILE')
    if _file_digest(path)!=expected:
        raise ValueError('CHECKPOINT_BYTE_DIGEST_MISMATCH')


def _rows_digest(ledger):
    return digest({table:ledger.conn.execute(
        'SELECT * FROM '+table+' ORDER BY '+key).fetchall()
        for table,key in _TABLES})


def preflight_checkpoint(checkpoint,*,checkpoint_sha256,last_hash,events,seals,days=5,world_id='w1'):
    if any(type(v) is not str or not re.fullmatch('[0-9a-f]{64}',v)
           for v in (checkpoint_sha256,last_hash)):
        raise ValueError('EXPECTED_DIGEST_REQUIRED')
    if any(type(v) is not int or v<0 for v in (events,seals)) or type(days) is not int or not 1<=days<=30:
        raise ValueError('EXPECTED_COUNTS_OR_HORIZON_INVALID')
    source=Path(checkpoint).resolve()
    _frozen(source,checkpoint_sha256)
    with TemporaryDirectory(prefix='sorok-successor-preflight-') as d:
        dst=Path(d)/'copy.sqlite'
        shutil.copyfile(source,dst)
        _frozen(dst,checkpoint_sha256)
        ledger=ResearchLedger(dst)
        try:
            audit=ledger.verify_chain()
            if (audit['last_hash'],audit['events'],audit['source_seals_verified'])!=(last_hash,events,seals):
                raise ValueError('CHECKPOINT_ANCESTRY_MISMATCH')
            rows=_rows_digest(ledger)
            _,world=ledger.world(world_id);actors=ledger.actors()
            logical=digest({'world':world,'actors':actors})
            counts=Counter()
            packets=[]
            for aid,actor in sorted(actors.items()):
                packet=prospective_course_packet(world,actor,days)
                packets.append(digest(packet))
                counts.update(q['option']['operation'] for q in packet['options'])
            if _rows_digest(ledger)!=rows or ledger.verify_chain()!=audit:
                raise ValueError('SUCCESSOR_PROJECTION_MUTATED_CHECKPOINT')
            result={'checkpoint_sha256':checkpoint_sha256,'last_hash':last_hash,
                    'events':events,'source_seals':seals,'rows_digest':rows,
                    'logical_digest':logical,'clock':world['clock'],'actor_count':len(actors),
                    'horizon_days':days,'option_counts':dict(sorted(counts.items())),
                    'actor_local_packet_digests':packets,
                    'status':'READ_ONLY_SUCCESSOR_PROJECTION_VERIFIED',
                    'no_election_or_settlement_or_migration':True}
        finally:
            ledger.close()
    _frozen(source,checkpoint_sha256)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkpoint')
    p.add_argument('--checkpoint-sha256',required=True)
    p.add_argument('--last-hash',required=True)
    p.add_argument('--events',required=True,type=int)
    p.add_argument('--seals',required=True,type=int)
    p.add_argument('--days',type=int,default=5)
    p.add_argument('--world-id',default='w1')
    p.add_argument('--expected-head',required=True)
    a=p.parse_args()
    cwd=Path(__file__).resolve().parent
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=cwd,text=True).strip()
    if head!=a.expected_head or subprocess.check_output(
            ['git','status','--porcelain','--untracked-files=no'],cwd=cwd,text=True).strip():
        raise ValueError('SUCCESSOR_CHECKOUT_NOT_EXACT')
    result=preflight_checkpoint(a.checkpoint,checkpoint_sha256=a.checkpoint_sha256,
        last_hash=a.last_hash,events=a.events,seals=a.seals,days=a.days,world_id=a.world_id)
    print(json.dumps({'head':head,**result},sort_keys=True))


if __name__=='__main__':
    main()
