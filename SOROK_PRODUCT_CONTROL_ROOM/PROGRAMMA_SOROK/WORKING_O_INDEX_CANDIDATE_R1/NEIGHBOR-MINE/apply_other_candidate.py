"""Finite substantive append to existing CAS, no remigration or new custody.
Run only on disposable hydrated predecessor with external exact pins. All old
logical graph rows must survive and all new payloads enter same CAS triggers.
"""
from pathlib import Path
import json,time
from neighbor_mine import require,sha,dump,conn
from neighbor_mine_org import derive,meta,validate
from neighbor_mine_physical import profile,table_digest
from neighbor_mine_r2 import rehash
B=Path(__file__).resolve().parent
BASE='70422714a8e58d7d199b4382876188cece4cbbff46b979871f5ec1a21f23decf'
DB='990a940c1777330c038bdbb5f973eabc24bd9b1c411c2c983a5b2f6f5defd2c9'
LOCK='2604356cf0969abe70bb70416d6b4bb09aa4275c3d1b4bbfcb61ae4b1dd54a72'
require(sha((B/'MANIFEST.json').read_bytes())==BASE,'OTHER_EXACT_BASE_MANIFEST')
require(sha((B/'neighbor_mine.sqlite').read_bytes())==DB,'OTHER_EXACT_BASE_DB')
m=json.loads((B/'MANIFEST.json').read_text());require(m['physical_economy']['archive_sha256']=='f75c3bbf035e9bc21024cf9365eb16b82e996bcfc0adc02f09b1da7290ac1675','OTHER_INHERITED_CUSTODY')
c=conn(B/'neighbor_mine.sqlite',False);before=profile(c)
stat=lambda:{'payload_count':c.execute('select count(*) from nm_payload').fetchone()[0],'chunk_count':c.execute('select count(*) from nm_chunk').fetchone()[0],'unique_chunk_body_bytes':c.execute('select sum(nbytes) from nm_chunk').fetchone()[0]}
priorstat=stat();source_tables=[r[0] for r in c.execute("select name from sqlite_master where type='view' and name not like 'org_%' order by name")];nativebefore={t:table_digest(c,t) for t in source_tables};start=time.perf_counter();g,counts,outside=derive(B,c);receipt={}
with c:
    for table,rows in g.rows().items():
        prior=set(c.execute('SELECT * FROM '+table));new=set(rows);require(prior<=new,'OTHER_PRIOR_LOSS:'+table);delta=[r for r in rows if r not in prior]
        if delta:c.executemany('INSERT INTO '+table+' VALUES('+','.join('?' for _ in delta[0])+')',delta)
        require(set(c.execute('SELECT * FROM '+table))==new,'OTHER_LOGICAL_EQUALITY:'+table)
        receipt[table]={'prior':len(prior),'added':len(delta),'total':len(new),'prior_minus_new':len(prior-new)}
    require(not c.execute('PRAGMA foreign_key_check').fetchall(),'OTHER_FK')
    m['candidate_extension']='INDEPENDENT_OTHER_OFFSCREEN_LOCAL_EXECUTED_UNRECEIVED'
    c.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
require(nativebefore=={t:table_digest(c,t) for t in source_tables},'OTHER_NATIVE_CONSERVATION')
after=profile(c);poststat=stat();c.close()
(B/'ORG_MANIFEST.json').write_text(json.dumps(meta(B,counts,outside),indent=2)+'\n');(B/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
(B/'other_population_receipt.json').write_text(json.dumps({'conservation':receipt,'other':counts['actual_implementation']['other'],'predecessor_manifest':BASE,'predecessor_db':DB,'inherited_source_custody_sha256':m['physical_economy']['archive_sha256'],'native_view_digests':nativebefore,'physical_before':before,'physical_after':after,'cas_before':priorstat,'cas_after':poststat,'delta_cas':{k:poststat[k]-v for k,v in priorstat.items()},'native_sources_changed':False,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size'],'append_and_verification_seconds':time.perf_counter()-start,'current_cic_refresh':'HELD: #1302 observed fe5af44810d38553e667da0aedc8756cf6d90a73; inherited CIC unchanged'},indent=2)+'\n');rehash(B)
print(json.dumps(receipt));print(json.dumps(counts['actual_implementation']['other']));print(json.dumps({'before':priorstat,'after':poststat,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size']}));validate(B,LOCK);print('ORG FULL DERIVATION ROUNDTRIP PASS')
