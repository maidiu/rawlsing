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
BASE='8b8f8451081b89aacf45278d65f54d44021cf569feab9de0ff2c33452ba02043'
DB='dc314e5f3838507e7ef5a2f7f11b0e3409eb74c76d0f7dea5ae002f0a0acf2ff'
LOCK='2604356cf0969abe70bb70416d6b4bb09aa4275c3d1b4bbfcb61ae4b1dd54a72'
require(sha((B/'MANIFEST.json').read_bytes())==BASE,'RECIPROCAL_EXACT_BASE_MANIFEST')
require(sha((B/'neighbor_mine.sqlite').read_bytes())==DB,'RECIPROCAL_EXACT_BASE_DB')
m=json.loads((B/'MANIFEST.json').read_text());require(m['physical_economy']['archive_sha256']=='f75c3bbf035e9bc21024cf9365eb16b82e996bcfc0adc02f09b1da7290ac1675','RECIPROCAL_CUSTODY')
c=conn(B/'neighbor_mine.sqlite',False);before=profile(c)
stat=lambda:{'payload_count':c.execute('select count(*) from nm_payload').fetchone()[0],'chunk_count':c.execute('select count(*) from nm_chunk').fetchone()[0],'unique_chunk_body_bytes':c.execute('select sum(nbytes) from nm_chunk').fetchone()[0]}
priorstat=stat();source_tables=[r[0] for r in c.execute("select name from sqlite_master where type='view' and name not like 'org_%' order by name")];nativebefore={t:table_digest(c,t) for t in source_tables};start=time.perf_counter();g,counts,outside=derive(B,c);receipt={}
# Existing version rows are immutable. Exactly these criterion heads are advanced;
# no historical endpoint is rebound. FK constraints remain on throughout.
allowed={x[0] for x in counts["a24_cic_intake"]["advanced_heads"]};require(len(allowed)==7,"RECIPROCAL_HEAD_COUNT")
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
    m['candidate_extension']='A24_B16_B17_RECIPROCAL_HUMAN_CORRESPONDENCE_UNRECEIVED';m['a24_cic_delta']=counts['a24_cic_intake'];m['late_independent_intake']=counts['late_independent_intake']['counts']
    c.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
require(nativebefore=={t:table_digest(c,t) for t in source_tables},'RECIPROCAL_NATIVE_CONSERVATION');after=profile(c);poststat=stat();c.close()
(B/'ORG_MANIFEST.json').write_text(json.dumps(meta(B,counts,outside),indent=2)+'\n');(B/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
(B/'a24_b16_b17_population_receipt.json').write_text(json.dumps({'conservation':receipt,'advanced_criterion_heads':sorted(allowed),'reciprocal':counts['reciprocal_intake'],'a24':counts['a24_cic_intake'],'human':counts['a24_human_correspondence'],'B16_B17':counts['late_independent_intake'],'targeted_cic_delta':counts['targeted_cic_delta'],'predecessor_manifest':BASE,'predecessor_db':DB,'inherited_source_custody_sha256':m['physical_economy']['archive_sha256'],'native_view_digests':nativebefore,'physical_before':before,'physical_after':after,'cas_before':priorstat,'cas_after':poststat,'delta_cas':{k:poststat[k]-v for k,v in priorstat.items()},'native_sources_changed':False,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size'],'append_and_verification_seconds':time.perf_counter()-start},indent=2)+'\n');rehash(B)
print(json.dumps(receipt));print(json.dumps(counts['a24_human_correspondence']));print(json.dumps(counts['a24_cic_intake']));print(json.dumps(counts['late_independent_intake']['counts']));print(json.dumps(counts['targeted_cic_delta']));print(json.dumps({'before':priorstat,'after':poststat,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size']}));validate(B,LOCK);print('ORG FULL DERIVATION ROUNDTRIP PASS')
