#!/usr/bin/env python3
"""Exact per-class BLOB bytes, cross-class shared bodies counted once, dbstat page overhead separate."""
import json,sqlite3,struct,sys,zipfile
from collections import defaultdict
from pathlib import Path
from neighbor_mine_physical import PAYLOAD_COLS,qb,profile
p=Path(sys.argv[1]);archive=Path(sys.argv[2]);c=sqlite3.connect(p)
chunks={i:n for i,n in c.execute('SELECT id,length(body) FROM nm_chunk')};payloads={i:(n,recipe,ext) for i,n,recipe,ext in c.execute('SELECT id,nbytes,recipe,external FROM nm_payload')};members=defaultdict(set);pclasses=defaultdict(set);out={}
for t,cols in PAYLOAD_COLS.items():
 for col in cols:
  name=t+'.'+col;refs=[x[0] for x in c.execute('SELECT '+qb(col)+' FROM '+qb(t+'_nm'))];ids=set(refs);cs=set();ex=set()
  for i in ids:
   n,recipe,external=payloads[i];pclasses[i].add(name)
   if external is not None:ex.add(i)
   else:cs.update(struct.unpack('<'+'I'*(len(recipe)//4),recipe))
  for i in cs:members[i].add(name)
  out[name]={'references':len(refs),'unique_payload_references':len(ids),'logical_reference_bytes':sum(payloads[i][0] for i in refs),'distinct_payload_bytes':sum(payloads[i][0] for i in ids),'external_payloads':len(ex),'external_logical_bytes':sum(payloads[i][0] for i in ex),'unique_chunk_body_bytes_reachable':sum(chunks[i] for i in cs),'recipe_bytes_reachable':sum(len(payloads[i][1] or b'') for i in ids)}
for name,d in out.items():
 d['exclusive_chunk_body_bytes']=sum(chunks[i] for i,cs in members.items() if cs=={name});d['shared_chunk_body_bytes_reachable']=d['unique_chunk_body_bytes_reachable']-d['exclusive_chunk_body_bytes'];d['exclusive_recipe_bytes']=sum(len(payloads[i][1] or b'') for i,cs in pclasses.items() if cs=={name})
shared=sum(chunks[i] for i,cs in members.items() if len(cs)>1);exclusive=sum(chunks[i] for i,cs in members.items() if len(cs)==1);unref=sum(chunks[i] for i in set(chunks)-set(members));m={'classes':out,'body_bytes_exclusive_all_classes':exclusive,'body_bytes_shared_once':shared,'body_bytes_unreferenced':unref,'body_bytes_total':sum(chunks.values()),'physical_table_pages':profile(c),'qualification':'Body byte counts exact; shared bodies overlap in per-class reachable figures and counted once globally. SQLite pages/index overhead shared and separately measured by dbstat; no arbitrary per-class page attribution.'}
assert exclusive+shared+unref==sum(chunks.values());c.close()
with zipfile.ZipFile(archive) as z:
 idx=json.loads(z.read('INDEX.json'))['paths'];groups=defaultdict(set);seen=set();stats={}
 for n,d in idx.items():group=n.split('/')[0];groups[group].add(d['sha256'])
 for g,ds in groups.items():
  stats[g]={'paths':sum(n.split('/')[0]==g for n in idx),'unique_blobs':len(ds),'reachable_raw_bytes':sum(z.getinfo('blobs/'+s).file_size for s in ds),'reachable_compressed_body_bytes':sum(z.getinfo('blobs/'+s).compress_size for s in ds)};seen|=ds
 m['archive_classes']=stats;m['archive_unique_raw_bytes']=sum(z.getinfo('blobs/'+s).file_size for s in seen);m['archive_unique_compressed_body_bytes']=sum(z.getinfo('blobs/'+s).compress_size for s in seen)
print(json.dumps(m,indent=2))
