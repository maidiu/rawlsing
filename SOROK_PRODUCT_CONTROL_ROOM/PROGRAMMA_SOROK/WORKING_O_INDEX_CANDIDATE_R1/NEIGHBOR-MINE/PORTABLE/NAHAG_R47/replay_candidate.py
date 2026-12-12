#!/usr/bin/env python3
"""Exact R47 candidate replay, not selected native authority."""
import hashlib,json,os,sqlite3,subprocess,sys,tempfile,zipfile,zlib,stat
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'REPLAY.json').read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
    base,out=map(Path,sys.argv[1:3])
    need(not out.exists(),'OUTPUT_EXISTS')
    need(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION)==j['runtime'],'RUNTIME')
    for p in j['inputs']:
        b=(root/p['name']).read_bytes()
        need(len(b)==p['bytes'] and sha(b)==p['sha256'] and blob(b)==p['blob'],'INPUT:'+p['name'])
    need(fs(base)==j['predecessor']['archive'],'R46_ARCHIVE')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='r47-',dir=out.parent) as td:
        b=Path(td)/'B';r=Path(td)/'R'
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        need(fs(b/'MANIFEST.json')==j['predecessor']['manifest'],'R46_MANIFEST')
        env=dict(os.environ,PYTHONHASHSEED='17',PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(root/'apply_r47.py'),str(b),str(root),str(r)],check=True,env=env)
        o=j['output'];m=json.loads((r/'MANIFEST.json').read_bytes())
        need(fs(r/'MANIFEST.json')==o['manifest_sha256'] and fs(r/'neighbor_mine.sqlite')==o['db_sha256'] and (r/'neighbor_mine.sqlite').stat().st_size==o['db_bytes'] and len(m['payloads'])==o['payloads'],'R47_OUTPUT_TUPLE')
        need((r/'NAHAG_R47_receipt.json').read_bytes()==(root/'NAHAG_R47_receipt.json').read_bytes(),'RECEIPT_BYTES')
        a=out/'R47_NATIVE.zip'
        with zipfile.ZipFile(a,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in sorted(['MANIFEST.json']+list(m['payloads'])):
                raw=(r/n).read_bytes()
                if n!='MANIFEST.json':need(len(raw)==m['payloads'][n]['bytes'] and sha(raw)==m['payloads'][n]['sha256'],'PAYLOAD:'+n)
                zi=zipfile.ZipInfo(n,(2026,12,11,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        need(a.stat().st_size==o['archive_bytes'] and fs(a)==o['archive_sha256'],'EXACT_ARCHIVE')
        (out/'NAHAG_R47_receipt.json').write_bytes((r/'NAHAG_R47_receipt.json').read_bytes())
    print('R47_DURABLE_CANDIDATE_REPLAY_PASS',json.dumps(j['output'],sort_keys=True))
if __name__=='__main__':main()
