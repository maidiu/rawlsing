"""Reconstruct previously executed R2 documentary navigation from exact R64."""
import hashlib,json,os,sqlite3,stat,subprocess,sys,tempfile,zipfile,zlib
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'REPLAY.json').read_bytes())
def need(ok,msg):
    if not ok:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def verify_tree(r):
    m=json.loads((r/'MANIFEST.json').read_bytes())
    for n,v in m['payloads'].items():
        p=PurePosixPath(n);need(not p.is_absolute() and '..' not in p.parts and '\\' not in n,'PATH')
        f=r/n;need(f.is_file() and f.stat().st_size==v['bytes'] and fs(f)==v['sha256'],'PAYLOAD:'+n)
    return m
def main():
    base,out=map(Path,sys.argv[1:3]);pre=j['base'];o=j['output']
    need(not out.exists(),'OUTPUT_EXISTS')
    need(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION)==j['runtime'],'RUNTIME')
    need(blob(root/'PLAN.json')==j['source']['plan_blob'] and blob(root/'apply_ruh_r2.py')==j['source']['script_blob'] and fs(root/'apply_ruh_r2.py')==o['apply_sha256'],'SOURCE')
    need(fs(base)==pre['archive_sha256'],'R64_ARCHIVE')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='ruh-r2-',dir=out.parent) as td:
        t=Path(td);b=t/'B';r=t/'R'
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        m=verify_tree(b)
        need(set(ns)==set(m['payloads'])|{'MANIFEST.json'} and len(m['payloads'])==pre['payloads'],'BASE_SET')
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_TUPLE')
        env=dict(os.environ,PYTHONHASHSEED='17',PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(root/'apply_ruh_r2.py'),str(b),str(root/'PLAN.json'),str(r),pre['manifest'],pre['db'],j['source']['plan_blob']],check=True,env=env)
        m=verify_tree(r)
        need(fs(r/'MANIFEST.json')==o['manifest'] and fs(r/'neighbor_mine.sqlite')==o['db'] and fs(r/'RUH_NATIVE_R2_RECEIPT.json')==o['receipt'] and len(m['payloads'])==o['payloads'],'OUTPUT_TUPLE')
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_MUTATION')
        receipt=json.loads((r/'RUH_NATIVE_R2_RECEIPT.json').read_bytes())
        need(receipt['counts']==j['counts'],'SCOPE')
        archive=out/'RUH_NATIVE_R2.zip'
        with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in ['MANIFEST.json']+sorted(m['payloads']):
                zi=zipfile.ZipInfo(n,(2026,12,12,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,(r/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(archive) as z:
            need(z.testzip() is None and set(z.namelist())==set(m['payloads'])|{'MANIFEST.json'},'OUTPUT_ZIP')
        need(archive.stat().st_size==o['archive_bytes'] and fs(archive)==o['archive_sha256'],'EXACT_ARCHIVE')
        (out/'RUH_NATIVE_R2_RECEIPT.json').write_bytes((r/'RUH_NATIVE_R2_RECEIPT.json').read_bytes())
    print('RUH_NATIVE_R2_EXACT_REPLAY_PASS',json.dumps(o,sort_keys=True))
if __name__=='__main__':main()
