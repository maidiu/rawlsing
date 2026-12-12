import hashlib,json,os,sqlite3,subprocess,sys,tempfile,zipfile,zlib,stat
from pathlib import Path,PurePosixPath
root=Path(__file__).resolve().parent
j=json.loads((root/'FIRST_EXECUTION.json').read_bytes())
def need(v,msg):
    if not v:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def verify_tree(r):
    m=json.loads((r/'MANIFEST.json').read_bytes())
    for n,v in m['payloads'].items():
        p=PurePosixPath(n);need(not p.is_absolute() and '..' not in p.parts and '\\' not in n,'PATH')
        f=r/n;need(f.is_file() and f.stat().st_size==v['bytes'] and fs(f)==v['sha256'],'PAYLOAD:'+n)
    return m
def main():
    base,out=map(Path,sys.argv[1:3]);pre=j['base']
    need(not out.exists(),'OUTPUT_EXISTS')
    need(dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION)==j['runtime'],'RUNTIME')
    for n,k in [('PLAN_R59.json','plan'),('generate_r60.py','generator')]:
        p=root/n;need(fs(p)==j[k+'_sha256'] and blob(p.read_bytes())==j[k+'_blob'],'SOURCE:'+n)
    need(fs(base)==pre['archive_sha256'],'R59_ARCHIVE')
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix='r60-',dir=out.parent) as td:
        t=Path(td);b=t/'B';r=t/'R';r2=t/'R2';a=t/'apply_r60.py'
        with zipfile.ZipFile(base) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'BASE_ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename);need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'ZIP_PATH')
            z.extractall(b)
        m=verify_tree(b)
        need(set(ns)==set(m['payloads'])|{'MANIFEST.json'} and len(m['payloads'])==pre['payloads'],'BASE_SET')
        need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_TUPLE')
        need(fs(b/'apply_r58.py')==j['source_apply_r58_sha256'],'SOURCE_APPLY')
        subprocess.run([sys.executable,'-B',str(root/'generate_r60.py'),str(b/'apply_r58.py'),str(root/'PLAN_R59.json'),str(a)],check=True)
        need(fs(a)==j['generated_apply_sha256'],'GENERATED_APPLY')
        for seed,d in [('17',r),('31',r2)]:
            env=dict(os.environ,PYTHONHASHSEED=seed,PYTHONDONTWRITEBYTECODE='1')
            subprocess.run([sys.executable,'-B',str(a),str(b),str(root),str(d)],check=True,env=env)
            verify_tree(d)
            need(fs(b/'MANIFEST.json')==pre['manifest'] and fs(b/'neighbor_mine.sqlite')==pre['db'],'BASE_MUTATION')
        for n in ['MANIFEST.json','ORG_MANIFEST.json','neighbor_mine.sqlite','NAHAG_R60_receipt.json']:
            need(fs(r/n)==fs(r2/n),'CROSS_SEED:'+n)
        m=verify_tree(r);a=out/'NAHAG_R60.zip'
        with zipfile.ZipFile(a,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for n in ['MANIFEST.json']+sorted(m['payloads']):
                zi=zipfile.ZipInfo(n,(2026,12,12,0,0,0));zi.external_attr=0o100644<<16
                z.writestr(zi,(r/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(a) as z:
            need(z.testzip() is None and set(z.namelist())==set(m['payloads'])|{'MANIFEST.json'},'OUTPUT_ZIP')
        receipt=json.loads((r/'NAHAG_R60_receipt.json').read_bytes())
        need(len(receipt['decisions'])==8 and receipt['conservation']['grade_promotions']==0 and receipt['ruh_strategy']['current_membership_successors'],'PROPOSAL_SCOPE')
        o=dict(archive_bytes=a.stat().st_size,archive_sha256=fs(a),manifest_sha256=fs(r/'MANIFEST.json'),db_sha256=fs(r/'neighbor_mine.sqlite'),db_bytes=(r/'neighbor_mine.sqlite').stat().st_size,payloads=len(m['payloads']),receipt_sha256=fs(r/'NAHAG_R60_receipt.json'),counts=receipt['counts'],conservation=receipt['conservation'],navigation=len(receipt['navigation']),historical_bindings=len(receipt['historical_bindings_preserved']),ruh=receipt['ruh_strategy'],cross_seed='PASS')
        need(all(o[k]==v for k,v in j['known_local_output'].items()),'LOCAL_EXPECTED_TUPLE')
        (out/'NAHAG_R60_receipt.json').write_bytes((r/'NAHAG_R60_receipt.json').read_bytes())
        (out/'FIRST_EXECUTION_RECEIPT.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
    print('R60_FIRST_CANDIDATE_EXECUTION_PASS',json.dumps(o,sort_keys=True))
if __name__=='__main__':main()
