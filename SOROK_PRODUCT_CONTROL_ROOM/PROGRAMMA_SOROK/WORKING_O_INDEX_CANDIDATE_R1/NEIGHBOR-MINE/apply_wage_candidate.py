from pathlib import Path
import json,sqlite3
from neighbor_mine_org import derive,meta,validate
from neighbor_mine_r2 import rehash
from neighbor_mine import sha,dump
b=Path(__file__).resolve().parent;assert sha((b/'neighbor_mine.sqlite').read_bytes())=='01dd01c5e108c776e4fa0ea2be0c3058b1743a667805166f5d5a393b38baba11','EXPECTED_INHERITED_DB_HASH';c=sqlite3.connect(b/'neighbor_mine.sqlite');c.execute('PRAGMA foreign_keys=ON')
g,counts,outside=derive(b,c); receipt={}
with c:
 for table,rows in g.rows().items():
  prior=set(c.execute('SELECT * FROM '+table));new=set(rows);assert prior<=new,(table,'prior loss',len(prior-new));delta=[r for r in rows if r not in prior]
  if delta:c.executemany('INSERT INTO '+table+' VALUES('+','.join('?' for _ in delta[0])+')',delta)
  receipt[table]={'prior':len(prior),'added':len(delta),'total':len(new),'prior_minus_new':len(prior-new)}
 assert not c.execute('PRAGMA foreign_key_check').fetchall()
c.close();(b/'ORG_MANIFEST.json').write_text(json.dumps(meta(b,counts,outside),indent=2)+'\n');m=json.loads((b/'MANIFEST.json').read_text());m['inherited_tool_commit']=m['tool_commit'];m['candidate_extension']='WAGE_SUCCESSOR_LOCAL_EXECUTED_UNRECEIVED';m['tool_commit']=None;
with sqlite3.connect(b/'neighbor_mine.sqlite') as db:
 db.executemany('INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)',[(k,dump(v)) for k,v in m.items() if k!='payloads'])
(b/'MANIFEST.json').write_text(json.dumps(m,indent=2)+'\n');(b/'wage_population_receipt.json').write_text(json.dumps({'conservation':receipt,'wage':counts['actual_implementation']['wage'],'inherited_source_cut':m['source_commit'],'current_cic_refresh':'HELD: common #1302 moved to 58af7ce5a63e555b33ece4a595665e618d664a0d'},indent=2)+'\n');rehash(b)
print(json.dumps(receipt));validate(b,sha((b/'r2_source_locks.json').read_bytes()));print('ORG FULL DERIVATION ROUNDTRIP PASS')
