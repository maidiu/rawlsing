"""Read-only R100 raw artifact and current native query readback."""
import hashlib,json,sys,tempfile,zipfile,sqlite3,stat
from pathlib import Path,PurePosixPath
def need(ok,msg):
    if not ok:raise ValueError(msg)
def fs(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    j=json.loads((Path(__file__).resolve().parent/'FIRST_EXECUTION.json').read_bytes())
    first=json.loads(Path(sys.argv[2]).read_bytes());e={k:first[k] for k in ('archive_bytes','archive_sha256','manifest_sha256','db_sha256','receipt_sha256','apply_sha256','payloads')};need(all(e[k]==v for k,v in j['known_output'].items()),'EXPECTED_OUTPUT');a=Path(sys.argv[1])
    need(a.stat().st_size==e['archive_bytes'] and fs(a)==e['archive_sha256'],'ARCHIVE')
    with tempfile.TemporaryDirectory() as td:
        r=Path(td)
        with zipfile.ZipFile(a) as z:
            ns=z.namelist();need(len(ns)==len(set(ns)) and z.testzip() is None,'ZIP')
            for i in z.infolist():
                p=PurePosixPath(i.filename)
                need(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not stat.S_ISLNK(i.external_attr>>16),'PATH')
            z.extractall(r)
        m=json.loads((r/'MANIFEST.json').read_bytes());need(fs(r/'MANIFEST.json')==e['manifest_sha256'],'MANIFEST')
        need(len(m['payloads'])==e['payloads'] and set(ns)==set(m['payloads'])|{'MANIFEST.json'},'MEMBERS')
        for n,v in m['payloads'].items():
            p=r/n;need(p.stat().st_size==v['bytes'] and fs(p)==v['sha256'],'MEMBER:'+n)
        d=r/'neighbor_mine.sqlite';rec=r/'NAHAG_R100_receipt.json'
        need(fs(d)==e['db_sha256'] and fs(rec)==e['receipt_sha256'] and fs(r/'apply_r100.py')==e['apply_sha256'],'TUPLE')
        receipt=json.loads(rec.read_bytes());sys.path.insert(0,str(r))
        from neighbor_mine_org import query
        with sqlite3.connect(d.as_uri()+'?mode=ro',uri=True) as c:
            need(c.execute('pragma integrity_check').fetchall()==[('ok',)] and not c.execute('pragma foreign_key_check').fetchall(),'DB')
            heads=dict(c.execute('select * from org_head'))
            for q in receipt['decisions']+receipt['navigation']:
                need(heads[q['id']]==q['after'],'HEAD:'+q['id'])
        for q in receipt['decisions']:
            need(query(r,'build',q['id'],expected=e['manifest_sha256'],limit=3,expand=True)['object']['version']==q['after'],'COLD_BUILD')
            need(query(r,'impact',q['id'],expected=e['manifest_sha256'],limit=3)['focus']==q['id'],'COLD_IMPACT')
        need(fs(d)==e['db_sha256'],'MUTATION')
        print('R100_ARTIFACT_READBACK_PASS',json.dumps({'output':e,'decisions':[{'id':q['id'],'before':q['before'],'after':q['after'],'grade':q['grade']} for q in receipt['decisions']],'navigation':[{'id':q['id'],'before':q['before'],'after':q['after']} for q in receipt['navigation']],'counts':receipt['counts'],'conservation':receipt['conservation'],'strategy':receipt['ruh_strategy']},sort_keys=True))
if __name__=='__main__':main()
