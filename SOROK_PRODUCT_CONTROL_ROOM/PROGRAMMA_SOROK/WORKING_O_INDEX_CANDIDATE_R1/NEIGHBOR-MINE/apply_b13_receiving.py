"""Append exact independent B13 proposal to the disjoint routine/CIC candidate."""
import json,time
from pathlib import Path
from neighbor_mine import conn,sha,require,dump
from neighbor_mine_org import derive,meta,validate
from neighbor_mine_physical import profile,table_digest
from neighbor_mine_r2 import rehash
B=Path(__file__).resolve().parent;BASE='592bab863d4e064c36695365858bdd3138852e90b5cbff6b709120af054365a6';DB='b390404b181b601eb11d3fdc73f5f1cb2da5b4143f36a83f1ddba792f4087193';LOCK='2604356cf0969abe70bb70416d6b4bb09aa4275c3d1b4bbfcb61ae4b1dd54a72'
require(sha((B/'MANIFEST.json').read_bytes())==BASE and sha((B/'neighbor_mine.sqlite').read_bytes())==DB,'B13_INTERMEDIATE_EXACT_BASE')
m=json.loads((B/'MANIFEST.json').read_text());c=conn(B/'neighbor_mine.sqlite',False);before=profile(c);start=time.perf_counter()
stat=lambda:{'payload_count':c.execute('select count(*) from nm_payload').fetchone()[0],'chunk_count':c.execute('select count(*) from nm_chunk').fetchone()[0],'unique_chunk_body_bytes':c.execute('select sum(nbytes) from nm_chunk').fetchone()[0]}
bs=stat();tabs=[r[0] for r in c.execute("select name from sqlite_master where type='view' and name not like 'org_%' order by name")];nd={t:table_digest(c,t) for t in tabs};g,counts,outside=derive(B,c);receipt={}
with c:
 for table,rows in g.rows().items():
  prior=set(c.execute('SELECT * FROM '+table));new=set(rows);require(prior<=new,'B13_PREVIOUS_ROW_LOSS:'+table);delta=[r for r in rows if r not in prior]
  if delta:c.executemany('INSERT INTO '+table+' VALUES('+','.join('?' for _ in delta[0])+')',delta)
  require(set(c.execute('SELECT * FROM '+table))==new,'B13_EXACT_LOGICAL_EQUALITY:'+table);receipt[table]={'prior':len(prior),'added':len(delta),'total':len(new),'prior_minus_new':len(prior-new)}
 require(not c.execute('PRAGMA foreign_key_check').fetchall(),'B13_FK')
 m['candidate_extension']='RECURRENT_LIFE_CIC_TARGETED_AND_B13_PROPOSED_INDEPENDENT_JUDGMENTS';m['b13_independent_evidence']=json.loads((B/'b13_receive_lock.json').read_text())
 c.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
require(nd=={t:table_digest(c,t) for t in tabs},'B13_NATIVE_CONSERVATION');after=profile(c);ps=stat();c.close()
(B/'ORG_MANIFEST.json').write_text(json.dumps(meta(B,counts,outside),indent=2)+'\n');(B/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n')
(B/'b13_receiving_population_receipt.json').write_text(json.dumps({'conservation':receipt,'b13':counts['actual_implementation']['b13'],'intermediate_manifest':BASE,'intermediate_db':DB,'native_view_digests':nd,'physical_before':before,'physical_after':after,'delta_cas':{k:ps[k]-v for k,v in bs.items()},'growth_bytes':(after['page_count']-before['page_count'])*after['page_size'],'append_seconds':time.perf_counter()-start,'scope':'Exact B13 delta reconstruction on disjoint current intermediate, all 45 original pins unchanged. Independent proposed judgments preserved, no new authority.'},indent=2)+'\n');rehash(B)
print(json.dumps(receipt));print(json.dumps(counts['actual_implementation']['b13']));print(json.dumps({'before':bs,'after':ps,'growth_bytes':(after['page_count']-before['page_count'])*after['page_size']}));validate(B,LOCK);print('B13 EXACT REBASED ORG DERIVATION PASS')
