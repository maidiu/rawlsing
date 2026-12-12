import hashlib,gzip,json,os,sqlite3,subprocess,sys,tempfile,zipfile,zlib,stat
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'REPLAY.json').read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    base,out=map(Path,sys.argv[1:3]); o=j['output'];pre=j['predecessor']
    need(not out.exists(),'OUTPUT_EXISTS');need(fs(base)==pre['archive_sha256'],'R56_ARCHIVE')
    need((sys.version.split()[0],sqlite3.sqlite_version,zlib.ZLIB_RUNTIME_VERSION)==('3.13.5','3.46.1','1.3.1'),'RUNTIME')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='r57-',dir=out.parent) as td:
        t=Path(td);b=t/'B';r=t/'R';plan=t/'plan.json';apply=t/'apply_r57.py'
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        need(fs(b/'MANIFEST.json')==pre['manifest_sha256'] and fs(b/'neighbor_mine.sqlite')==pre['db_sha256'],'BASE_TUPLE')
        plan.write_bytes(gzip.decompress((root/'plan.json.gz').read_bytes()))
        need(fs(plan)==j['plan_sha256'],'PLAN_SHA')
        subprocess.run([sys.executable,'-B',str(root/'generate.py'),str(b/'apply_r56.py'),str(plan),str(apply)],check=True)
        need(fs(apply)==o['apply_sha256'],'APPLY_SHA')
        env=dict(os.environ,PYTHONHASHSEED='17',PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(apply),str(b),str(root),str(r)],check=True,env=env)
        m=json.loads((r/'MANIFEST.json').read_bytes());a=out/'R57_NATIVE.zip'
        need(fs(r/'MANIFEST.json')==o['manifest_sha256'] and fs(r/'neighbor_mine.sqlite')==o['db_sha256'] and (r/'neighbor_mine.sqlite').stat().st_size==o['db_bytes'] and len(m['payloads'])==o['payloads'] and fs(r/'NAHAG_R57_receipt.json')==o['receipt_sha256'],'OUTPUT_TUPLE')
        with zipfile.ZipFile(a,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in sorted(['MANIFEST.json']+list(m['payloads'])):
                raw=(r/n).read_bytes()
                if n!='MANIFEST.json':need(len(raw)==m['payloads'][n]['bytes'] and hashlib.sha256(raw).hexdigest()==m['payloads'][n]['sha256'],'PAYLOAD:'+n)
                zi=zipfile.ZipInfo(n,(2026,12,12,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        need(a.stat().st_size==o['archive_bytes'] and fs(a)==o['archive_sha256'],'ARCHIVE')
        (out/'NAHAG_R57_receipt.json').write_bytes((r/'NAHAG_R57_receipt.json').read_bytes())
    print('R57_DURABLE_CANDIDATE_REPLAY_PASS',json.dumps(o,sort_keys=True))
if __name__=='__main__':main()
