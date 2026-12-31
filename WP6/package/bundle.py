"""Deterministic ZIP writer. Run after both trials, from the package directory."""
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def build(destination):
    root=Path(__file__).resolve().parents[1]
    trials=root/'trials'
    f5=(trials/'F5'/'SEMANTICS.json').read_bytes()
    if f5!=(trials/'F89'/'SEMANTICS.json').read_bytes():
        raise ValueError('trial drift')
    files=[]
    for folder in (root/'authority',root/'package',trials/'F5',trials/'F89'):
        for path in folder.rglob('*'):
            if path.is_symlink():
                raise ValueError('unexpected link')
            if path.is_file() and '__pycache__' not in path.parts and path.name!='.DS_Store':
                files.append(path)
    with ZipFile(destination,'w') as z:
        for file in sorted(files):
            meta=ZipInfo('WP5/'+file.relative_to(root).as_posix(),date_time=(1980,1,1,0,0,0))
            meta.create_system=3
            meta.external_attr=0o100644<<16
            z.writestr(meta,file.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
    return hashlib.sha256(Path(destination).read_bytes()).hexdigest()


if __name__=='__main__':
    print(build(sys.argv[1]))
