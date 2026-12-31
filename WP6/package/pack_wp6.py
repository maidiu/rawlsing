"""Canonical archive of the sealed package and its two measured trials."""
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from pathlib import Path
from hashlib import sha256
import sys
import json
from scale_wp6.freeze import verify


def pack(dest):
    root=Path(__file__).resolve().parents[1]
    trials=root/'trials'
    for name in ('SEMANTICS.json','EVENTS_5000.jsonl.gz'):
        if (trials/'F5'/name).read_bytes()!=(trials/'F89'/name).read_bytes():
            raise ValueError('unmatched trials')
    s=json.loads((trials/'F5/SEMANTICS.json').read_bytes())
    bench=json.loads((trials/'F5/BENCHMARK.json').read_bytes())
    seal=json.loads((root/'authority/MODEL_FREEZE.json').read_bytes())
    if verify(root/'package',seal,s['courts'],bench.get('selection_pairs',bench['pairs']))!=s['freeze']:
        raise ValueError('seal')
    files=[]
    for p in [root/'authority',root/'package',trials/'F5',trials/'F89']:
        for f in p.rglob('*'):
            if f.is_symlink():
                raise ValueError('unexpected link')
            if f.is_file() and '__pycache__' not in f.parts and f.name!='.DS_Store':
                files.append(f)
    with ZipFile(dest,'w') as z:
        for f in sorted(files):
            info=ZipInfo('WP6/'+f.relative_to(root).as_posix(),date_time=(1980,1,1,0,0,0))
            info.external_attr=0o100644<<16
            info.create_system=3
            z.writestr(info,f.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
    return sha256(Path(dest).read_bytes()).hexdigest()


if __name__=='__main__':
    print(pack(sys.argv[1]))
