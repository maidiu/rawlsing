#!/usr/bin/env python3
"""Authenticated migration from a prior package ZIP; no changes to previous release."""
import argparse, json, shutil, zipfile, time, os, sys
from pathlib import Path
from neighbor_mine_physical import *

def main():
    p=argparse.ArgumentParser();p.add_argument('old_zip',type=Path);p.add_argument('out',type=Path);p.add_argument('--expected-zip-sha256',required=True);p.add_argument('--expected-manifest-sha256',required=True);p.add_argument('--expected-db-sha256',required=True);a=p.parse_args()
    check(sha(a.old_zip.read_bytes())==a.expected_zip_sha256,'PREDECESSOR_ZIP_HASH')
    check(not a.out.exists(),'DESTINATION_EXISTS');a.out.mkdir();old=a.out/'predecessor';old.mkdir();new=a.out/'working';new.mkdir()
    with zipfile.ZipFile(a.old_zip) as z:
        check(len(set(z.namelist()))==len(z.namelist()) and all(not x.is_dir() and not (x.external_attr>>16)&0o170000==0o120000 and (old/x.filename).resolve().is_relative_to(old.resolve()) for x in z.infolist()),'PREDECESSOR_UNSAFE_ZIP')
        check(z.testzip() is None,'PREDECESSOR_CRC');z.extractall(old)
    rawm=(old/'MANIFEST.json').read_bytes();check(sha(rawm)==a.expected_manifest_sha256,'PREDECESSOR_MANIFEST_HASH');m=json.loads(rawm)
    check(set(m['payloads'])=={x.relative_to(old).as_posix() for x in old.rglob('*') if x.is_file() and x.name!='MANIFEST.json'},'PREDECESSOR_FILE_SET')
    for n,d in m['payloads'].items():
        b=(old/n).read_bytes();check(len(b)==d['bytes'] and sha(b)==d['sha256'],'PREDECESSOR_PAYLOAD:'+n)
    db=old/'neighbor_mine.sqlite';check(sha(db.read_bytes())==a.expected_db_sha256,'PREDECESSOR_DB_HASH')
    archive=a.out/ARCHIVE;meta=create_archive(old,archive,m)
    for n in m['payloads']:
        if n=='neighbor_mine.sqlite' or n in meta['archive_paths']:continue
        q=new/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(old/n,q)
    # Old code remains exact in predecessor. New connector preserves existing logical interface.
    for n in ('neighbor_mine_physical.py','migrate_physical.py'):
        shutil.copyfile(Path(__file__).with_name(n),new/n)
    target=new/'neighbor_mine.sqlite';migration=migrate(db,target,meta)
    sys.path.insert(0,str(old.resolve())) # native bank row decoder from authenticated predecessor
    before=connect(db);after=connect(target);os.environ['NM_SOURCE_ARCHIVE']=str(archive.resolve())
    start=time.perf_counter();equal={}
    for t in migration['table_counts']:
        if t=='meta':
            x=dict(before.execute('SELECT * FROM meta'));y=dict(after.execute('SELECT * FROM meta'));check(x=={k:v for k,v in y.items() if k!='physical_economy'},'META_CONSERVATION');equal[t]={'original_keys':len(x),'additional_key':'physical_economy'};continue
        x=table_digest(before,t);y=table_digest(after,t);check(x==y,'PHYSICAL_ROW_CONSERVATION:'+t);equal[t]=x
    sec=time.perf_counter()-start
    check(after.execute('PRAGMA integrity_check').fetchall()==[('ok',)] and not after.execute('PRAGMA foreign_key_check').fetchall(),'PHYSICAL_POST_INTEGRITY')
    receipt={'schema':SCHEMA,'predecessor_zip_sha256':a.expected_zip_sha256,'predecessor_manifest_sha256':a.expected_manifest_sha256,'predecessor_db_sha256':a.expected_db_sha256,'before_db_bytes':db.stat().st_size,'after_db_bytes':target.stat().st_size,'archive_bytes':archive.stat().st_size,'archive_sha256':meta['archive_sha256'],'before_profile':profile(before),'after_profile':stats(after),'migration':migration,'exact_logical_row_equivalence':equal,'reconstruction_all_tables_seconds':sec,'source_archive_paths':len(meta['archive_paths']),'source_archive_unique_blobs':meta['archive_unique_blobs'],'status':'LOCAL_AUTHOR_MIGRATION_EXECUTED_NOT_INDEPENDENTLY_RECEIVED'}
    before.close();after.close()
    # Logical interface compatibility. Non-economy packages still use original connector.
    path=new/'neighbor_mine.py';text=path.read_text();text=text.replace('    c.execute("PRAGMA foreign_keys=ON")\n    return c','    c.execute("PRAGMA foreign_keys=ON")\n    from neighbor_mine_physical import register\n    return register(c,p.resolve().parent)')
    text=text.replace('def file_payloads(root):\n    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="MANIFEST.json")','def file_payloads(root):\n    detached=set(read(root/"MANIFEST.json").get("physical_economy",{}).get("archive_paths",{})) if (root/"MANIFEST.json").exists() else set()\n    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix()!="MANIFEST.json" and p.relative_to(root).as_posix() not in detached)')
    text=text.replace('    src=out/"source"\n    for n,l in m["source_locks"].items():','    for n,d in m.get("physical_economy",{}).get("archive_paths",{}).items():\n        b=path(out,n).read_bytes()\n        require(len(b)==d["bytes"] and sha(b)==d["sha256"],"DETACHED_SOURCE_HASH:"+n)\n    src=out/"source"\n    for n,l in m["source_locks"].items():')
    path.write_text(text)
    # Ancestry retains original insertion order, explicitly qualified on physical table.
    path=new/'neighbor_mine_org.py';text=path.read_text();text=text.replace('FROM org_version WHERE object_id=? ORDER BY rowid",(i,))','FROM "+("org_version_nm" if c.execute("SELECT 1 FROM sqlite_master WHERE name=\'org_version_nm\'").fetchone() else "org_version")+" WHERE object_id=? ORDER BY rowid",(i,))');path.write_text(text)
    # Old negative controls continue via registered compatibility connection; mutation occurs on disposable copies.
    for path in new.glob('test*.py'):
        text=path.read_text();
        if 'sqlite3.connect(' in text:
            text=text.replace('sqlite3.connect(', 'physical_connect(')
            # All test copies intentionally use writable connection, preserving original no-FK default for negatives.
            text='from neighbor_mine_physical import register as physical_register\nimport sqlite3 as _physical_sqlite\nfrom pathlib import Path as _PhysicalPath\ndef physical_connect(p): return physical_register(_physical_sqlite.connect(p),_PhysicalPath(p).resolve().parent)\n'+text
            path.write_text(text)
    # Update manifest with only working files. Detached raw source custody independently hashed.
    (new/'physical_migration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    m.pop('payloads');m['physical_economy']=meta
    (new/'MANIFEST.json').write_text(json.dumps({**m,'payloads':{n.relative_to(new).as_posix():{'bytes':n.stat().st_size,'sha256':sha(n.read_bytes())} for n in sorted(new.rglob('*')) if n.is_file() and n.name!='MANIFEST.json'}},indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('before_db_bytes','after_db_bytes','archive_bytes','source_archive_paths','source_archive_unique_blobs','reconstruction_all_tables_seconds')}));print('MANIFEST',sha((new/'MANIFEST.json').read_bytes()),'DATABASE',sha(target.read_bytes()))
if __name__=='__main__':main()
