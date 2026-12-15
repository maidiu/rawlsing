#!/usr/bin/env python3
"""Author physical economy court. Original logical rows, exact native versions and retrieval; no authority promotion."""
import argparse,json,os,shutil,sqlite3,subprocess,sys,tempfile,time,zipfile
from pathlib import Path
from neighbor_mine_physical import connect,table_digest,Store,sha,check,hydrate,stats,PAYLOAD_COLS
from neighbor_mine import authenticate_query,detailed_build,query,dump
from neighbor_mine_org import query as org_query
from neighbor_mine_actual import view
from neighbor_mine_r2 import query as r2_query

def refusal(fn,word):
    try:fn()
    except Exception as e:print('REFUSED',word,type(e).__name__,str(e)[:180]);return
    raise ValueError('NEGATIVE_ACCEPTED:'+word)

def main():
    p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('archive',type=Path);p.add_argument('--old-manifest',required=True);p.add_argument('--new-manifest',required=True);p.add_argument('--phase',choices=['all','equivalence','public','adversaries'],default='all');a=p.parse_args();old=a.old.resolve();new=a.new.resolve();arch=a.archive.resolve();os.environ['NM_SOURCE_ARCHIVE']=str(arch)
    om=authenticate_query(old,a.old_manifest);nm=authenticate_query(new,a.new_manifest);check(sha(arch.read_bytes())==nm['physical_economy']['archive_sha256'],'ARCHIVE_SHA');a0=connect(old/'neighbor_mine.sqlite');b0=connect(new/'neighbor_mine.sqlite')
    times={}
    if a.phase in ('all','equivalence'):
        times={};ts=time.perf_counter();tables=[r[0] for r in a0.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name<>'meta' ORDER BY rowid")]
        for t in tables:check(table_digest(a0,t)==table_digest(b0,t),'ROW_MULTISET:'+t)
        check(dict(a0.execute('SELECT * FROM meta'))=={k:v for k,v in b0.execute('SELECT * FROM meta') if k!='physical_economy'},'META_CONSERVATION');print('ALL_LOGICAL_TABLES_EXACT',len(tables), 'meta+1',time.perf_counter()-ts)
        # Complete native detailed BUILD sweep from authenticated connection; public envelope samples separately.
        total=0;members=0;missing=0;ts=time.perf_counter()
        for cid,payload,op in a0.execute('select c.id,c.payload,o.payload from criterion c join obligation o on o.id=c.obligation order by c.obligation_ordinal,c.criterion_ordinal'):
            pb,ob=b0.execute('select c.payload,o.payload from criterion c join obligation o on o.id=c.obligation where c.id=?',(cid,)).fetchone();check((pb,ob)==(payload,op),'NATIVE_PAYLOAD:'+cid)
            orig=detailed_build(a0,json.loads(payload),json.loads(op));new_detail=detailed_build(b0,json.loads(pb),json.loads(ob));check(orig==new_detail,'DETAILED_BUILD:'+cid)
            for loc in new_detail['recorded_refinement_scopes']:check(not loc['unresolved_joints'],'NATIVE_UNRESOLVED_JOINT');members+=len(loc['native_locator']['joints'])
            missing+=sum(len(e.get('absent_native_fields',[])) for e in new_detail['recorded_receiving_links']);total+=1
        print('FULL_AUTHENTICATED_NATIVE_DETAILED_BUILD_SWEEP',total,members,missing,'seconds',time.perf_counter()-ts)
        # All known actual relations, transformations and requirement joins use same view function on both physical stores.
        ids=[r[0] for r in a0.execute("SELECT id FROM org_object WHERE kind IN ('actual_relation','required_relation','transformation') ORDER BY id")]
        for ident in ids:
            check(view(a0,ident,limit=10)==view(b0,ident,limit=10),'ACTUAL_VIEW:'+ident)
        print('EXACT_ACTUAL_RELATION_VIEWS',len(ids))
        a0.close();b0.close()
    else:a0.close();b0.close()
    if a.phase in ('all','public'):
        # Representative public entrypoints (same source lock and output; authenticated distinct external manifests).
        def call(root,args,manifest):
            st=time.perf_counter();r=subprocess.run([sys.executable,'-B',str(root/args[0]),*args[1:],'--expected-package-manifest-sha256',manifest],cwd=root,check=True,capture_output=True);return r.stdout,time.perf_counter()-st
        cases={
          'native_BUILD':['neighbor_mine.py','build','.','CO-CIC-008.01','--detail','--max-chars','120000'],
          'native_IMPACT':['neighbor_mine.py','impact','.','M16','--max-chars','120000'],
          'actual_leaf_BUILD':['neighbor_mine.py','build','.','CO-A:CO-A-R26.C01','--organization','--actual','--org-limit','20','--max-chars','120000'],
          'actual_IMPACT':['neighbor_mine.py','impact','.','ACTUAL-REL:R87:REPRO:care_cost_floor_adverse','--organization','--actual','--org-limit','20','--max-chars','120000'],
          'actual_FRONTIER':['neighbor_mine.py','frontier','.','--organization','--actual','--org-limit','10','--max-chars','120000'],
          'effective_SPEC':['neighbor_mine_r2.py','spec','.','NB-R062','--namespace','NEIGHBOR-B','--expand','--max-chars','500000'],
          'supporting_BANK':['neighbor_mine_r2.py','bank','.','M16','--expand','--max-chars','120000']}
        for k,v in cases.items():
            x,t0=call(old,v,a.old_manifest);y,t1=call(new,v,a.new_manifest);check(x==y,'PUBLIC_OUTPUT_MISMATCH:'+k);times[k]={'before_seconds':t0,'after_seconds':t1,'output_bytes':len(x),'output_sha256':sha(x)};print('EXACT_PUBLIC',k,times[k])
    if a.phase in ('all','adversaries'):
        # Ordinary primary queries require no historical archive. Select source-backed bank body only on demand.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);db=root/'neighbor_mine.sqlite';shutil.copyfile(new/'neighbor_mine.sqlite',db);os.environ['NM_SOURCE_ARCHIVE']=str(root/'missing.zip');c=connect(db,False)
            check(c.execute("SELECT payload FROM org_version WHERE version=(SELECT version FROM org_head WHERE object_id='CO-A:CO-A-R26')").fetchone() is not None,'PRIMARY_WITHOUT_ARCHIVE')
            external=c.execute("SELECT id FROM nm_payload WHERE external LIKE '%native_record%' LIMIT 1").fetchone()[0];s=Store(c,root);refusal(lambda:s.get(external),'MISSING_BANK_ARCHIVE')
            os.environ['NM_SOURCE_ARCHIVE']=str(arch);check(isinstance(Store(c,root).get(external),str),'BANK_ON_DEMAND_RESTORE')
            wrong=root/'wrong.zip';wrong.write_bytes(arch.read_bytes()+b'!');os.environ['NM_SOURCE_ARCHIVE']=str(wrong);refusal(lambda:Store(c,root).get(external),'ARCHIVE_CORRUPTION');os.environ['NM_SOURCE_ARCHIVE']=str(arch)
            # Change exact stored chunk bytes, recipe and source pointer separately; reject and restore each transaction.
            ref=c.execute('SELECT payload FROM org_version_nm WHERE object_id=? ORDER BY rowid LIMIT 1',('CO-A:CO-A-R26',)).fetchone()[0];orig=Store(c,root).get(ref);recipe=c.execute('SELECT recipe FROM nm_payload WHERE id=?',(ref,)).fetchone()[0];import struct
            chunk=struct.unpack('<I',recipe[:4])[0]
            c.execute('BEGIN');c.execute("UPDATE nm_chunk SET body=? WHERE id=?",(b'invalid',chunk));refusal(lambda:Store(c,root).get(ref),'CHUNK_CORRUPTION');c.rollback();check(Store(c,root).get(ref)==orig,'CHUNK_RESTORE')
            c.execute('BEGIN');c.execute('UPDATE nm_payload SET recipe=? WHERE id=?',(struct.pack('<I',4294967295),ref));refusal(lambda:Store(c,root).get(ref),'RECIPE_SEVERANCE');c.rollback();check(Store(c,root).get(ref)==orig,'RECIPE_RESTORE')
            c.execute('BEGIN');original_ext=c.execute('SELECT external FROM nm_payload WHERE id=?',(external,)).fetchone()[0];j=json.loads(original_ext);j['ordinal']+=1;c.execute('UPDATE nm_payload SET external=? WHERE id=?',(json.dumps(j),external));refusal(lambda:Store(c,root).get(external),'SOURCE_COORDINATE_CORRUPTION');c.rollback();check(Store(c,root).get(external) is not None,'SOURCE_COORDINATE_RESTORE')
            # Physical growth: repeated existing payload does not allocate new bytes, actual new payload shares chunks.
            n0=c.execute('SELECT count(*) FROM nm_payload').fetchone()[0];k0=c.execute('SELECT count(*) FROM nm_chunk').fetchone()[0];c.execute('BEGIN');s=Store(c,root);check(s.put(orig)==ref,'EXACT_CONTENT_REUSE');check(c.execute('SELECT count(*) FROM nm_payload').fetchone()[0]==n0 and c.execute('SELECT count(*) FROM nm_chunk').fetchone()[0]==k0,'DUPLICATE_ALLOCATION');c.rollback();c.close()
    if a.phase in ('all','adversaries'):print('PHYSICAL_REUSE_NEGATIVE_AND_RESTORE_PASS')
    if times:print('PUBLIC_TIMINGS',json.dumps(times))
    print('AUTHOR_PHYSICAL_ECONOMY_PHASE_PASS_NOT_INDEPENDENT_RECEIVING',a.phase)
if __name__=='__main__':main()
