#!/usr/bin/env python3
"""Lossless physical projection; stable legacy logical SQL API, content-addressed bytes.
Source archive is a custody artifact, not a second editable master. Never changes organism.
"""
import argparse, hashlib, json, os, re, sqlite3, struct, time, zlib, zipfile
from pathlib import Path
from functools import lru_cache
SCHEMA='NEIGHBOR_MINE_PHYSICAL_CAS_V1'
ARCHIVE='NEIGHBOR_MINE_R87_SOURCE_CUSTODY_20261202.zip'
PAYLOAD_COLS={'source_file':['raw'],'logical_cic':['raw'],'obligation':['payload'],'criterion':['required','residual','payload'],'evidence':['payload'],'refinement_round':['payload'],'paragraph_route':['payload'],'original_function':['payload'],'ledger_pr':['payload'],'functional_link':['payload'],'r2_source':['raw'],'r2_record':['payload'],'r2_effective':['payload'],'org_version':['payload','provenance']}

def sha(b): return hashlib.sha256(b).hexdigest()
def check(ok, reason):
    if not ok: raise ValueError(reason)
def jbytes(v): return (json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)).encode()
def qb(n):return '"'+n.replace('"','""')+'"'
def raw(v):return v if isinstance(v,bytes) else v.encode('utf-8')
# Resynchronizing anchors over exact bytes; no JSON normalization, whitespace or unicode changes.
# Every chunk limited to 4096 bytes. Hash-selected punctuation anchors allow nested unchanged text reuse.
def chunks(b):
    start=0
    for m in re.finditer(rb'[,}\]\n]',b):
        end=m.end()
        if end-start<384:continue
        if end-start>=4096 or zlib.crc32(b[max(0,end-16):end])&15==0:
            while end-start>4096:yield b[start:start+4096];start+=4096
            yield b[start:end];start=end
    while len(b)-start>4096:yield b[start:start+4096];start+=4096
    if start<len(b):yield b[start:]

class Store:
    def __init__(self,c,root):self.c=c;self.root=Path(root);self.archive=None;self.meta=None
    def put(self,v,locator=None):
        b=raw(v); typ='B' if isinstance(v,bytes) else 'T'; h=hashlib.sha256(b).digest()
        hit=self.c.execute('SELECT id,external FROM nm_payload WHERE digest=? AND value_type=?',(h,typ)).fetchone()
        if hit and (locator is not None or hit[1] is None):return hit[0]
        if locator is None:
            refs=[]
            for part in chunks(b):
                d=hashlib.sha256(part).digest();r=self.c.execute('SELECT id FROM nm_chunk WHERE digest=?',(d,)).fetchone()
                if not r:r=(self.c.execute('INSERT INTO nm_chunk(digest,nbytes,body) VALUES(?,?,?)',(d,len(part),part)).lastrowid,)
                refs.append(r[0])
            recipe=struct.pack('<'+'I'*len(refs),*refs); external=None
        else:recipe=None;external=json.dumps(locator,separators=(',',':'))
        if hit:
            self.c.execute('UPDATE nm_payload SET recipe=?,external=NULL WHERE id=?',(recipe,hit[0]));return hit[0]
        return self.c.execute('INSERT INTO nm_payload(digest,value_type,nbytes,recipe,external) VALUES(?,?,?,?,?)',(h,typ,len(b),recipe,external)).lastrowid
    def archive_meta(self):
        if self.meta is None:
            row=self.c.execute("SELECT value FROM meta WHERE key='physical_economy'").fetchone()
            check(row is not None,'PHYSICAL_ARCHIVE_METADATA_REQUIRED');self.meta=json.loads(row[0])
        return self.meta
    def source(self,rel,digest):
        p=self.root/rel
        check(not Path(rel).is_absolute() and '..' not in Path(rel).parts,'UNSAFE_SOURCE_PATH')
        if p.is_file():
            check(p.resolve().is_relative_to(self.root.resolve()),'SOURCE_PATH_ESCAPE');b=p.read_bytes()
        else:
            if self.archive is None:
                meta=self.archive_meta();default=self.root/meta['archive_name'];default=default if default.is_file() else self.root.parent/meta['archive_name'];ap=Path(os.environ.get('NM_SOURCE_ARCHIVE',str(default)))
                check(ap.is_file(),'DETACHED_SOURCE_REQUIRED: '+str(ap))
                check(sha(ap.read_bytes())==meta['archive_sha256'],'DETACHED_ARCHIVE_HASH')
                self.archive=zipfile.ZipFile(ap);idx=self.archive.read('INDEX.json');check(sha(idx)==meta['archive_index_sha256'],'DETACHED_INDEX_HASH')
                self.index=json.loads(idx)['paths']
            check(self.index[rel]['sha256']==digest,'DETACHED_SOURCE_LOCATOR');b=self.archive.read('blobs/'+digest)
        check(sha(b)==digest,'DETACHED_SOURCE_HASH:'+rel);return b
    @lru_cache(maxsize=3)
    def bank_records(self,rel,digest,path):
        from neighbor_mine_r2 import rows
        return [jbytes(v) for _,v in rows(self.source(rel,digest),path)]
    def get(self,ref):
        row=self.c.execute('SELECT digest,value_type,nbytes,recipe,external FROM nm_payload WHERE id=?',(ref,)).fetchone()
        check(row is not None,'PHYSICAL_PAYLOAD_REFERENCE_MISSING');h,typ,n,recipe,external=row
        if external is not None:
            x=json.loads(external)
            if x['kind']=='source':b=self.source(x['path'],h.hex())
            else:
                check(x['kind']=='native_record','PHYSICAL_EXTERNAL_KIND')
                b=self.bank_records(x['path'],x['source_sha256'],x['native_path'])[x['ordinal']]
        else:
            ids=struct.unpack('<'+'I'*(len(recipe)//4),recipe); data=[]
            for i in ids:
                r=self.c.execute('SELECT digest,nbytes,body FROM nm_chunk WHERE id=?',(i,)).fetchone();check(r is not None,'PHYSICAL_CHUNK_MISSING')
                b=r[2];check(len(b)==r[1] and hashlib.sha256(b).digest()==r[0],'PHYSICAL_CHUNK_HASH');data.append(b)
            b=b''.join(data)
        check(len(b)==n and hashlib.sha256(b).digest()==h,'PHYSICAL_PAYLOAD_HASH');return b if typ=='B' else b.decode('utf-8')

def register(c,root):
    if c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='nm_payload'").fetchone():
        s=Store(c,root);c.create_function('nm_get',1,s.get);c.create_function('nm_put',1,s.put)
    return c

def connect(p,readonly=True):
    p=Path(p);c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) if readonly else sqlite3.connect(p)
    c.execute('PRAGMA foreign_keys=ON');return register(c,p.parent)

def profile(c):
    return {'page_size':c.execute('pragma page_size').fetchone()[0],'page_count':c.execute('pragma page_count').fetchone()[0],'freelist':c.execute('pragma freelist_count').fetchone()[0], 'physical_by_table':dict(c.execute('select name,sum(pgsize) from dbstat group by name order by 2 desc'))}

def create_archive(bundle,archive,manifest):
    # Detach raw native source estates, actual source bytes and exact replay output. Cache is not authority.
    paths={n:d for n,d in manifest['payloads'].items() if n.startswith(('source/','r2_source/','actual_source/','__pycache__/')) or n=='CO_B_SCOPED_EFFECTIVE_REPLAY.json'}
    idx={'schema':'NEIGHBOR_MINE_SOURCE_CUSTODY_V1','paths':paths};data=jbytes(idx)
    seen=set()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,d in paths.items():
            b=(bundle/n).read_bytes();check(len(b)==d['bytes'] and sha(b)==d['sha256'],'SOURCE_ARCHIVE_INPUT:'+n)
            if d['sha256'] not in seen:z.writestr('blobs/'+d['sha256'],b);seen.add(d['sha256'])
        z.writestr('INDEX.json',data)
    return {'schema':SCHEMA,'chunk_encoding':'RAW_EXACT_BYTES_V1','transport_encoding':'ZIP_LZMA','archive_name':archive.name,'archive_sha256':sha(archive.read_bytes()),'archive_index_sha256':sha(data),'archive_paths':paths,'archive_unique_blobs':len(seen),'archive_bytes':archive.stat().st_size}

def hydrate(bundle,archive,expected):
    m=json.loads((bundle/'MANIFEST.json').read_bytes());check(sha((bundle/'MANIFEST.json').read_bytes())==expected,'EXTERNAL_PACKAGE_MANIFEST_MISMATCH');meta=m['physical_economy']
    check(sha(archive.read_bytes())==meta['archive_sha256'],'DETACHED_ARCHIVE_HASH')
    with zipfile.ZipFile(archive) as z:
        data=z.read('INDEX.json');check(sha(data)==meta['archive_index_sha256'],'DETACHED_INDEX_HASH');idx=json.loads(data)['paths'];check(idx==meta['archive_paths'],'DETACHED_INDEX_LOCATORS')
        for n,d in idx.items():
            p=bundle/n;check(p.resolve().is_relative_to(bundle.resolve()),'UNSAFE_HYDRATE_PATH');b=z.read('blobs/'+d['sha256']);check(sha(b)==d['sha256'] and len(b)==d['bytes'],'DETACHED_SOURCE_HASH:'+n)
            if p.exists():check(p.read_bytes()==b,'HYDRATE_EXISTING_CONFLICT:'+n)
            else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    return len(idx)

def table_digest(c,t,cols=None):
    # Order-independent exact row multiset, preserving types and duplicate counts.
    hashes=[]
    for row in c.execute('SELECT * FROM '+qb(t)):
        h=hashlib.sha256()
        for v in row:
            b=raw(v) if isinstance(v,(str,bytes)) else repr(v).encode();tag=type(v).__name__.encode();h.update(struct.pack('<I',len(tag))+tag+struct.pack('<Q',len(b))+b)
        hashes.append(h.digest())
    return {'count':len(hashes),'sha256':sha(b''.join(sorted(hashes)))}

def migrate(src,dst,archive_meta):
    start=time.perf_counter();a=connect(src);b=sqlite3.connect(dst);b.execute('PRAGMA foreign_keys=OFF');b.execute('PRAGMA journal_mode=DELETE');b.execute('PRAGMA synchronous=OFF')
    tables=list(a.execute("SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid"));index=list(a.execute("SELECT name,tbl_name,sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL ORDER BY rowid"));store=Store(b,dst.parent)
    b.executescript('''CREATE TABLE nm_chunk(id INTEGER PRIMARY KEY,digest BLOB NOT NULL UNIQUE,nbytes INTEGER NOT NULL,body BLOB NOT NULL);
CREATE TABLE nm_payload(id INTEGER PRIMARY KEY,digest BLOB NOT NULL,value_type TEXT NOT NULL CHECK(value_type IN ('T','B')),nbytes INTEGER NOT NULL,recipe BLOB,external TEXT,CHECK((recipe IS NULL)!=(external IS NULL)),UNIQUE(digest,value_type));''')
    # Source metadata and bank record locators are preserved; supporting bank bodies resolve on demand.
    m=json.loads((src.parent/'R2_MANIFEST.json').read_bytes());loc={d['id']:{'path':'r2_source/'+d['cut']+'/'+d['path'],'sha':d['sha256'],'native_path':d['path'],'bank':d['namespace']=='SOROKUDA'} for d in m['files']}
    counts={};legacy={};exact_by_col={};class_stats={}
    def physical(t):return t+'_nm' if t in PAYLOAD_COLS else t
    for t,ddl in tables:
        orig=t;cols=[x[1] for x in a.execute('PRAGMA table_info('+qb(t)+')')];pc=PAYLOAD_COLS.get(t,[]);legacy[t]=cols
        ddl=re.sub(r'^CREATE TABLE\s+"?'+re.escape(t)+r'"?', 'CREATE TABLE '+qb(physical(t)),ddl)
        for p in PAYLOAD_COLS:ddl=re.sub(r'REFERENCES\s+'+re.escape(p)+r'\b','REFERENCES '+qb(physical(p)),ddl)
        for col in pc:ddl=re.sub(r'\b'+re.escape(col)+r'\s+(TEXT|BLOB)\b',col+' INTEGER REFERENCES nm_payload(id)',ddl)
        b.execute(ddl)
        q='INSERT INTO '+qb(physical(t))+' VALUES('+','.join('?' for _ in cols)+')'
        for row in a.execute('SELECT * FROM '+qb(t)+' ORDER BY rowid'):
            r=list(row)
            for col in pc:
                i=cols.index(col);v=r[i];ext=None;label=t+'.'+col
                st=class_stats.setdefault(label,{'logical_bytes':0,'references':0,'external_references':0,'external_bytes':0});st['logical_bytes']+=len(raw(v));st['references']+=1
                if t=='source_file':ext={'kind':'source','path':'source/'+r[0]}
                elif t=='r2_source':ext={'kind':'source','path':loc[r[0]]['path']}
                elif t=='r2_record' and loc[r[0]]['bank']:
                    d=loc[r[0]];ext={'kind':'native_record','path':d['path'],'source_sha256':d['sha'],'native_path':d['native_path'],'ordinal':r[1]}
                if ext:st['external_references']+=1;st['external_bytes']+=len(raw(v))
                r[i]=store.put(v,ext)
            b.execute(q,r)
        counts[t]=a.execute('SELECT count(*) FROM '+qb(t)).fetchone()[0]
    for name,t,ddl in index:
        if t in PAYLOAD_COLS:ddl=re.sub(r'\bON\s+'+re.escape(t)+r'\b','ON '+qb(physical(t)),ddl,flags=re.I)
        b.execute(ddl)
    for t,pc in PAYLOAD_COLS.items():
        cols=legacy[t];p=physical(t);info=a.execute('PRAGMA table_info('+qb(t)+')').fetchall();pk=[x[1] for x in sorted((x for x in info if x[5]),key=lambda x:x[5])];check(pk,'PHYSICAL_NO_PK:'+t)
        vals=','.join('nm_get('+qb(k)+') AS '+qb(k) if k in pc else qb(k) for k in cols)
        b.execute('CREATE VIEW '+qb(t)+' AS SELECT '+vals+' FROM '+qb(p))
        nv=','.join('nm_put(NEW.'+qb(k)+')' if k in pc else 'NEW.'+qb(k) for k in cols)
        where=' AND '.join(qb(k)+'=OLD.'+qb(k) for k in pk)
        # A metadata-only update preserves existing exact payload refs; changed payload is interned.
        updates=','.join(qb(k)+'=CASE WHEN NEW.'+qb(k)+' IS OLD.'+qb(k)+' THEN '+qb(k)+' ELSE nm_put(NEW.'+qb(k)+') END' if k in pc else qb(k)+'=NEW.'+qb(k) for k in cols)
        for op,sql in [('INSERT','INSERT INTO '+qb(p)+' VALUES('+nv+')'),('UPDATE','UPDATE '+qb(p)+' SET '+updates+' WHERE '+where),('DELETE','DELETE FROM '+qb(p)+' WHERE '+where)]:
            b.execute('CREATE TRIGGER '+qb('nm_'+t+'_'+op.lower())+' INSTEAD OF '+op+' ON '+qb(t)+' BEGIN '+sql+'; END')
    b.execute('INSERT INTO meta VALUES(?,?)',('physical_economy',jbytes(archive_meta).decode()));b.commit();b.execute('PRAGMA foreign_keys=ON');check(not b.execute('PRAGMA foreign_key_check').fetchall(),'PHYSICAL_FK');b.execute('VACUUM');b.close();a.close()
    return {'seconds':time.perf_counter()-start,'table_counts':counts,'payload_classes':class_stats}

def stats(c):
    p=c.execute('select count(*),sum(nbytes),sum(length(recipe)),sum(external is not null),sum(case when external is not null then nbytes else 0 end) from nm_payload').fetchone();ch=c.execute('select count(*),sum(nbytes),sum(length(body)) from nm_chunk').fetchone()
    internal_refs=c.execute('select sum(length(recipe)/4) from nm_payload where recipe is not null').fetchone()[0]
    internal_logical=c.execute('select sum(nbytes) from nm_payload where recipe is not null').fetchone()[0]
    return {'distinct_payloads':p[0],'distinct_payload_logical_bytes':p[1],'recipe_bytes':p[2],'external_payloads':p[3],'external_logical_bytes':p[4],'unique_chunks':ch[0],'unique_chunk_raw_bytes':ch[1],'stored_chunk_bytes':ch[2],'chunk_reference_count':internal_refs,'structural_reused_bytes':internal_logical-ch[1],**profile(c)}

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('hydrate');a.add_argument('bundle',type=Path);a.add_argument('archive',type=Path);a.add_argument('--expected-manifest-sha256',required=True)
    a=s.add_parser('source');a.add_argument('bundle',type=Path);a.add_argument('path');a.add_argument('--expected-manifest-sha256',required=True);a.add_argument('--start',type=int,default=0);a.add_argument('--limit',type=int,default=8192)
    a=s.add_parser('stats');a.add_argument('db',type=Path)
    a=p.parse_args()
    if a.cmd=='hydrate':print('HYDRATED',hydrate(a.bundle,a.archive,a.expected_manifest_sha256))
    elif a.cmd=='stats':print(json.dumps(stats(connect(a.db)),indent=2))
    else:
        from neighbor_mine import authenticate_query
        m=authenticate_query(a.bundle,a.expected_manifest_sha256);d=m['physical_economy']['archive_paths'][a.path];check(0<a.limit<=65536 and a.start>=0,'SOURCE_EXPANSION_BOUND');c=connect(a.bundle/'neighbor_mine.sqlite');b=Store(c,a.bundle).source(a.path,d['sha256']);import sys;sys.stdout.buffer.write(b[a.start:a.start+a.limit])
if __name__=='__main__':main()
