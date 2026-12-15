"""Append to inherited exact wage snapshot. Preserve all old graph rows and required identities."""
from pathlib import Path
import json,sqlite3
from neighbor_mine_org import derive,meta,validate
from neighbor_mine_r2 import rehash
from neighbor_mine import sha,dump,require
b=Path(__file__).resolve().parent
require(sha((b/'neighbor_mine.sqlite').read_bytes())=='0f1173e8893ff2a721bb2f9a14e95498adedce2df3efc2e6cd3b4a8bfb47d8bd','REPRO_EXPECTED_INHERITED_DB_HASH')
c=sqlite3.connect(b/'neighbor_mine.sqlite');c.execute('PRAGMA foreign_keys=ON');g,counts,outside=derive(b,c);receipt={}
with c:
 for table,rows in g.rows().items():
  prior=set(c.execute('SELECT * FROM '+table));new=set(rows);require(prior<=new,'REPRO_PRIOR_LOSS:'+table);delta=[r for r in rows if r not in prior]
  if delta:c.executemany('INSERT INTO '+table+' VALUES('+','.join('?' for _ in delta[0])+')',delta)
  receipt[table]={'prior':len(prior),'added':len(delta),'total':len(new),'prior_minus_new':len(prior-new)}
 require(not c.execute('PRAGMA foreign_key_check').fetchall(),'REPRO_FK')
c.close();(b/'ORG_MANIFEST.json').write_text(json.dumps(meta(b,counts,outside),indent=2)+'\n');m=json.loads((b/'MANIFEST.json').read_text());m['candidate_extension']='REPRODUCTIVE_CONTINUITY_SUCCESSOR_LOCAL_EXECUTED_UNRECEIVED'
with sqlite3.connect(b/'neighbor_mine.sqlite') as db:
 db.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
(b/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n');(b/'reproduction_population_receipt.json').write_text(json.dumps({'conservation':receipt,'reproduction':counts['actual_implementation']['reproduction'],'inherited_source_cut':m['source_commit'],'current_cic_refresh':'HELD: common #1302 observed a6dc59b2da15b2e07d780dd4b79c8c45a067690e'},indent=2)+'\n');rehash(b)
print(json.dumps(receipt));validate(b,sha((b/'r2_source_locks.json').read_bytes()));print('ORG FULL DERIVATION ROUNDTRIP PASS')
