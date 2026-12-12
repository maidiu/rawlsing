import hashlib,gzip,json,os,sqlite3,subprocess,sys,tempfile,zipfile,zlib,stat
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'REPLAY.json').read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
    base,out=map(Path,sys.argv[1:3]);o=j['output'];pre=j['base']
    need(not out.exists(),'OUTPUT_EXISTS')
    need(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION)==j['runtime'],'RUNTIME')
    need(fs(base)==pre['archive_sha256'],'R1_ARCHIVE')
    gz=(root/'R59_PLAN.json.gz').read_bytes();need(sha(gz)==j['plan_sha256'] and blob(gz)==j['source_plan_blob'],'PLAN')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='r59-',dir=out.parent) as td:
        t=Path(td);b=t/'B';r=t/'R';a=t/'apply_r59.py';plan=t/'R59_PLAN.json';plan.write_bytes(gzip.decompress(gz))
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_TUPLE')
        m=json.loads((b/'MANIFEST.json').read_bytes());need(set(ns)==set(m['payloads'])|{'MANIFEST.json'},'BASE_SET')
        env=dict(os.environ,PYTHONHASHSEED='17',PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(root/'generate_r59.py'),str(b/'apply_r58.py'),str(plan),str(a)],check=True,env=env)
        need(fs(a)==o['apply_sha256'],'GENERATED_APPLY')
        subprocess.run([sys.executable,'-B',str(a),str(b),str(root),str(r)],check=True,env=env)
        need(fs(r/'MANIFEST.json')==o['manifest_sha256'] and fs(r/'neighbor_mine.sqlite')==o['db_sha256'] and fs(r/'NAHAG_R59_receipt.json')==o['receipt_sha256'],'OUTPUT_TUPLE')
        m=json.loads((r/'MANIFEST.json').read_bytes());need(len(m['payloads'])==o['payloads'],'PAYLOAD_COUNT');archive=out/'NAHAG_R59.zip'
        with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in ['MANIFEST.json']+sorted(m['payloads']):
                raw=(r/n).read_bytes()
                if n!='MANIFEST.json':need(len(raw)==m['payloads'][n]['bytes'] and sha(raw)==m['payloads'][n]['sha256'],'PAYLOAD:'+n)
                zi=zipfile.ZipInfo(n,(2026,12,12,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        need(archive.stat().st_size==o['archive_bytes'] and fs(archive)==o['archive_sha256'],'EXACT_ARCHIVE')
        (out/'NAHAG_R59_receipt.json').write_bytes((r/'NAHAG_R59_receipt.json').read_bytes())
    print('R59_DURABLE_CANDIDATE_REPLAY_PASS',json.dumps(o,sort_keys=True))
if __name__=='__main__':main()
