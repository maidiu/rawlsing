import hashlib,json,os,sqlite3,subprocess,sys,tempfile,zipfile,zlib,stat
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'REPLAY.json').read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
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
    for n,k in [('PLAN.json','plan'),('generate_r62.py','generator')]:
        p=root/n;need(fs(p)==j[k+'_sha256'] and blob(p.read_bytes())==j[k+'_blob'],'SOURCE:'+n)
    need(fs(base)==pre['archive_sha256'],'R61_ARCHIVE')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='r62-',dir=out.parent) as td:
        t=Path(td);b=t/'B';r=t/'R';a=t/'apply_r62.py'
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        m=verify_tree(b)
        need(set(ns)==set(m['payloads'])|{'MANIFEST.json'} and len(m['payloads'])==pre['payloads'],'BASE_SET')
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_TUPLE')
        need(fs(b/'apply_r61.py')==j['source_apply_r61_sha256'],'SOURCE_APPLY')
        env=dict(os.environ,PYTHONHASHSEED='31',PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(root/'generate_r62.py'),str(b/'apply_r61.py'),str(root/'PLAN.json'),str(a)],check=True,env=env)
        need(fs(a)==j['generated_apply_sha256'],'GENERATED_APPLY')
        subprocess.run([sys.executable,'-B',str(a),str(b),str(root),str(r)],check=True,env=env)
        m=verify_tree(r)
        need(fs(r/'MANIFEST.json')==o['manifest_sha256'] and fs(r/'neighbor_mine.sqlite')==o['db_sha256'] and fs(r/'NAHAG_R62_receipt.json')==o['receipt_sha256'] and len(m['payloads'])==o['payloads'],'OUTPUT_TUPLE')
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_MUTATION')
        receipt=json.loads((r/'NAHAG_R62_receipt.json').read_bytes())
        need(len(receipt['decisions'])==10 and len(receipt['navigation'])==34 and len(receipt['ruh_strategy']['current_membership_successors'])==2 and receipt['conservation']['grade_promotions']==0,'SCOPE')
        archive=out/'NAHAG_R62.zip'
        with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in ['MANIFEST.json']+sorted(m['payloads']):
                zi=zipfile.ZipInfo(n,(2026,12,12,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,(r/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(archive) as z:
            need(z.testzip() is None and set(z.namelist())==set(m['payloads'])|{'MANIFEST.json'},'OUTPUT_ZIP')
        need(archive.stat().st_size==o['archive_bytes'] and fs(archive)==o['archive_sha256'],'EXACT_ARCHIVE')
        (out/'NAHAG_R62_receipt.json').write_bytes((r/'NAHAG_R62_receipt.json').read_bytes())
    print('R62_EXACT_REPLAY_PASS',json.dumps(o,sort_keys=True))
if __name__=='__main__':main()
