"""Direct CAS append: reciprocal intake, exact criterion head advancement, economy boundaries.
No remigration, no source-custody replacement, no native table relabelling.
"""
from pathlib import Path
import json,time
from neighbor_mine import require,sha,dump,conn
from neighbor_mine_org import derive,meta,validate
from neighbor_mine_physical import profile,table_digest
from neighbor_mine_r2 import rehash
B=Path(__file__).resolve().parent
BASE='082a909886e8f9f5814815313eb3f6a221993f263c3c2a9de62069e409bdf509'
DB='b755dd3a629b1a7376427afa3b70785409932c11a38cb51d319cdc1e11171f3c'
LOCK='2604356cf0969abe70bb70416d6b4bb09aa4275c3d1b4bbfcb61ae4b1dd54a72'
require(sha((B/'MANIFEST.json').read_bytes())==BASE,'RECIPROCAL_EXACT_BASE_MANIFEST')
require(sha((B/'neighbor_mine.sqlite').read_bytes())==DB,'RECIPROCAL_EXACT_BASE_DB')
m=json.loads((B/'MANIFEST.json').read_text());require(m['physical_economy']['archive_sha256']=='f75c3bbf035e9bc21024cf9365eb16b82e996bcfc0adc02f09b1da7290ac1675','RECIPROCAL_CUSTODY')
c=conn(B/'neighbor_mine.sqlite',False);before=profile(c)
stat=lambda:{'payload_count':c.execute('select count(*) from nm_payload').fetchone()[0],'chunk_count':c.execute('select count(*) from nm_chunk').fetchone()[0],'unique_chunk_body_bytes':c.execute('select sum(nbytes) from nm_chunk').fetchone()[0]}
for i,v in {'CIC:CO-CIC-001.01': '662414f673d5301aa1c22f3c8797004588b4df4b77fa6e435de4ccd63b8a6b59', 'CIC:CO-CIC-033.01': '8720b2b90ab3c369cf094b371621576edaddb6198ea63194381e29b9bf27b584', 'CIC:CO-CIC-010.04': '287690d36f35e24f48a4bf8c9282d62efbf938e6d2fd04bb805d829427a91436', 'CIC:NEIGHBOR-CIC-022.01': 'c7f00290a51fe5101e05e0bb7b109b18fe1012d87abab3f08d1262b4137ecc34', 'CIC:NEIGHBOR-CIC-014.06': 'f2a600800a86d96580817e1d1d0cc13b19212a7eb93d10753709a226d1568a33'}.items():require(c.execute('select version from org_head where object_id=?',(i,)).fetchone()==(v,), 'A23_CURRENT_BEFORE_PIN:'+i)
priorstat=stat();source_tables=[r[0] for r in c.execute("select name from sqlite_master where type='view' and name not like 'org_%' order by name")];nativebefore={t:table_digest(c,t) for t in source_tables};start=time.perf_counter();g,counts,outside=derive(B,c);receipt={}
# Existing version rows are immutable. Exactly these criterion heads are advanced;
# no historical endpoint is rebound. FK constraints remain on throughout.
allowed={x[0] for x in counts["a23_cic_intake"]["advanced_heads"]};require(len(allowed)==14,"RECIPROCAL_HEAD_COUNT")
with c:
    for table,rows in g.rows().items():
        prior=set(c.execute('SELECT * FROM '+table));new=set(rows);delta=[r for r in rows if r not in prior]
        if table=='org_head':
            old=dict(prior);newheads=dict(new);changed={i for i in old if old[i]!=newheads[i]};require(changed==allowed,'RECIPROCAL_EXACT_HEAD_CHANGE_SCOPE')
            for i in sorted(changed):
                require(c.execute('select previous_version from org_version where version=? and object_id=?',(newheads[i],i)).fetchone()==(old[i],),'RECIPROCAL_PREDECESSOR:'+i)
                c.execute('update org_head set version=? where object_id=? and version=?',(newheads[i],i,old[i]))
            delta=[r for r in delta if r[0] not in old]
        else:require(prior<=new,'RECIPROCAL_PRIOR_LOSS:'+table)
        if delta:c.executemany('INSERT INTO '+table+' VALUES('+','.join('?' for _ in delta[0])+')',delta)
        require(set(c.execute('SELECT * FROM '+table))==new,'RECIPROCAL_LOGICAL_EQUALITY:'+table)
        receipt[table]={'prior':len(prior),'added':len(delta),'total':len(new),'prior_minus_new':len(prior-new),'exactly_authorized_head_changes':len(allowed) if table=='org_head' else 0}
    require(not c.execute('PRAGMA foreign_key_check').fetchall(),'RECIPROCAL_FK')
    m['candidate_extension']='A23_FIVE_PARTITIONS_AND_OWNER_WITNESS_SCOPE_UNRECEIVED';m['a23_cic_delta']=counts['a23_cic_intake'];m['reciprocal_b_intake']=counts['reciprocal_intake']['B']['counts']
    c.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
require(nativebefore=={t:table_digest(c,t) for t in source_tables},'RECIPROCAL_NATIVE_CONSERVATION');after=profile(c);poststat=stat();c.close()
(B/'ORG_MANIFEST.json').write_text(json.dumps(meta(B,counts,outside),indent=2)+'\n');(B/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
(B/'owner_witness_population_receipt.json').write_text(json.dumps({'conservation':receipt,'advanced_criterion_heads':sorted(allowed),'reciprocal':counts['reciprocal_intake'],'a23':counts['a23_cic_intake'],'owner_witness':counts['owner_witness_execution'],'targeted_cic_delta':counts['targeted_cic_delta'],'predecessor_manifest':BASE,'predecessor_db':DB,'inherited_source_custody_sha256':m['physical_economy']['archive_sha256'],'native_view_digests':nativebefore,'physical_before':before,'physical_after':after,'cas_before':priorstat,'cas_after':poststat,'delta_cas':{k:poststat[k]-v for k,v in priorstat.items()},'native_sources_changed':False,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size'],'append_and_verification_seconds':time.perf_counter()-start},indent=2)+'\n');rehash(B)
print(json.dumps(receipt));print(json.dumps(counts['owner_witness_execution']));print(json.dumps(counts['a23_cic_intake']));print(json.dumps(counts['reciprocal_intake']['B']['counts']));print(json.dumps(counts['targeted_cic_delta']));print(json.dumps({'before':priorstat,'after':poststat,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size']}));validate(B,LOCK);print('ORG FULL DERIVATION ROUNDTRIP PASS')
