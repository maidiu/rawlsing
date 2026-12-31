"""Single-writer SQLite/WAL history. Only D materializes the support graph."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sqlite3
from astra_wp4 import digest
from cei_wp5.fields import Relation
from dunya_wp4.ledger import require

B='Family B'
D='Family D'
ARMS=('warm','cold','contention','transfer','restart')
RULES=(
    Relation('slot',(('food',2000,None),('time',30,None)),(('desk','CARE_MIN',30),)),
    Relation('paid',(('paid',1,None),('time',30,None),('permit',1,None))),
    Relation('renew',(('permit',1,None),('food',2000,None),('reserve',1,None))),
    Relation('witness',(('endorsement',1,None),('paid',1,None))))
BY_NAME={x.name:x for x in RULES}
SUPPORT={k:tuple(r.name for r in RULES if any(test[0]==k for test in r.clauses))
         for rule in RULES for k,_,_ in rule.clauses}

SCHEMA="""
CREATE TABLE IF NOT EXISTS batch(day INTEGER PRIMARY KEY,prior TEXT,seal TEXT,request TEXT,edges TEXT);
CREATE TABLE IF NOT EXISTS activity(day INTEGER, actor INTEGER,room INTEGER,rest INTEGER,load INTEGER,
 epoch INTEGER,effort INTEGER,made INTEGER,credit INTEGER,kcal INTEGER,minutes INTEGER,
 paid INTEGER,head TEXT, PRIMARY KEY(day,actor), UNIQUE(day,room)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS person ON activity(actor,day);
CREATE TABLE IF NOT EXISTS balance(actor INTEGER PRIMARY KEY,paid INTEGER,kcal INTEGER,minutes INTEGER,head TEXT);
CREATE TABLE IF NOT EXISTS changes(day INTEGER,site INTEGER,k TEXT,v INTEGER,PRIMARY KEY(day,site,k)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS facts(site INTEGER,k TEXT,v INTEGER,day INTEGER,PRIMARY KEY(site,k)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS custody(actor INTEGER PRIMARY KEY,day INTEGER,packet BLOB,seal TEXT);
CREATE TABLE IF NOT EXISTS archive(k TEXT PRIMARY KEY,packet BLOB,seal TEXT);
CREATE TABLE IF NOT EXISTS conflicts(day INTEGER,actor INTEGER,slot INTEGER,attempt INTEGER,
 PRIMARY KEY(day,actor,attempt)) WITHOUT ROWID;
"""
EXTRA="""
CREATE TABLE IF NOT EXISTS edges(site INTEGER,r TEXT,payload TEXT,PRIMARY KEY(site,r)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS support(site INTEGER,k TEXT,r TEXT,day INTEGER,
 PRIMARY KEY(site,k,r)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS reverse_edge ON support(r,site,day);
"""


def wire(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))


def key(x):
    return sha256(wire(x).encode()).hexdigest()


def measure_path(path):
    return sum(f.stat().st_size for f in (Path(str(path)+ending) for ending in ('','-wal','-shm'))
               if f.is_file())


def derive(group,rule):
    v={k:n for k,(n,t) in group.items()}
    version={k:t for k,(n,t) in group.items()}
    return wire(rule.derive(v,version))


def calculate(group,rule):
    """Independent table scan for B. Absence and a known negative remain distinct."""
    absent=[]
    failed=[]
    version=[]
    for k,lo,hi in rule.clauses:
        if k not in group:
            absent.append(k)
            version.append((k,None))
            continue
        n,t=group[k]
        version.append((k,t))
        if n<lo or hi is not None and n>hi:
            failed.append(k)
    return wire(dict(missing=absent,failed=failed,support=version,legs=rule.burden,
                     open=not absent and not failed))


class Store:
    def __init__(self,path,kind):
        require(kind in (B,D),'representation')
        self.path=path
        self.kind=kind
        self.db=sqlite3.connect(path,isolation_level=None)
        q=self.db.execute
        require(q('pragma journal_mode=WAL').fetchone()==('wal',),'WAL')
        q('pragma synchronous=FULL')
        q('pragma foreign_keys=ON')
        q('pragma cache_size=-8192')
        self.db.executescript(SCHEMA+(EXTRA if kind==D else ''))
        q('CREATE TABLE IF NOT EXISTS origin(mode TEXT PRIMARY KEY)')
        q('insert or ignore into origin values(?)',(kind,))
        require(q('select * from origin').fetchall()==[(kind,)],'mixed representation')

    def close(self):
        self.db.close()

    def state(self):
        return self.db.execute('select day,seal from batch order by day desc limit 1').fetchone() or (0,key('U-X/main'))

    def groups(self,replay=False):
        result={}
        query='select site,k,v,day from facts'
        if replay:
            query='select site,k,v,day from changes order by day'
        for site,k,v,t in self.db.execute(query):
            result.setdefault(site,{})[k]=(v,t)
        return result

    def refresh(self,changes,cold=False):
        # Invalidate all dependent edges, including unknown-to-known transitions.
        groups=self.groups(replay=cold)
        if cold:
            self.db.execute('delete from edges')
            self.db.execute('delete from support')
            require(groups==self.groups(),'replayed facts')
        target={(site,name) for site,k,v,day in changes for name in SUPPORT[k]}
        if cold or not self.db.execute('select 1 from edges limit 1').fetchone():
            target={(site,r.name) for site in groups for r in RULES}
        if not target:
            return
        edges=[]
        deps=[]
        for site,name in sorted(target):
            group=groups[site]
            rule=BY_NAME[name]
            edges.append((site,name,derive(group,rule)))
            deps.extend((site,k,name,group[k][1] if k in group else None) for k,_,_ in rule.clauses)
        self.db.executemany('insert or replace into edges values(?,?,?)',edges)
        self.db.executemany('insert or replace into support values(?,?,?,?)',deps)

    def read(self):
        if self.kind==B:
            return [(site,r.name,calculate(group,r)) for site,group in sorted(self.groups().items())
                    for r in sorted(RULES,key=lambda s:s.name)]
        stale=self.db.execute("""select 1 from support s left join facts f
             on s.site=f.site and s.k=f.k where s.day is not f.day limit 1""").fetchone()
        require(not stale,'stale support')
        return self.db.execute('select * from edges order by site,r').fetchall()

    def archive(self,name,packet):
        raw=wire(packet).encode()
        self.db.execute('insert into archive values(?,?,?)',(name,raw,sha256(raw).hexdigest()))

    def recover(self,name):
        raw,h=self.db.execute('select packet,seal from archive where k=?',(name,)).fetchone()
        require(sha256(raw).hexdigest()==h,'corrupt archive')
        return json.loads(raw)

    def events(self,actor):
        rows=self.db.execute('select * from activity where actor=? order by day',(actor,)).fetchall()
        require(all(t[0]==i+1 for i,t in enumerate(rows)),'missing transition')
        return [r[1:] for r in rows]

    def apply(self,day,rows,work,extra=None,interrupt=None):
        db=self.db
        request=key(rows)
        db.execute('begin immediate')
        try:
            old,prior=self.state()
            if old>=day:
                previous=db.execute('select request,seal from batch where day=?',(day,)).fetchone()
                require(previous and previous[0]==request,'conflicting retry')
                db.execute('rollback')
                work['retries']+=1
                return previous[1]
            require(day==old+1,'date order')
            actors=len(rows)
            last=dict(db.execute('select actor,paid from balance'))
            require(len(last)==actors or day==1,'population drift')
            accounts={}
            conflicts=[]
            unexerted=0
            for i,room,rest,load,epoch,effort,made,credit,k,m,paid,h in rows:
                require(i in range(actors) and 0<=credit<=made<=1 and
                        paid==last.get(i,0)+credit and effort>=made,'stock or credit')
                dest=accounts.setdefault(room//40,Counter())
                dest['food']+=k
                dest['time']+=m
                dest['paid']+=credit
                dest['count']+=1
                if not effort:
                    unexerted+=1
                elif not made:
                    conflicts.append((day,i,room//2,1))
            db.executemany('insert into activity values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                           ((day,*r) for r in rows))
            db.executemany('insert or replace into balance values(?,?,?,?,?)',
                           ((r[0],r[10],r[8],r[9],r[-1]) for r in rows))
            db.executemany('insert into conflicts values(?,?,?,?)',conflicts)
            writes=[]
            for site,q in sorted(accounts.items()):
                offer=dict(food=q['food']//q['count'],time=q['time']//q['count'],paid=q['paid'])
                if (day-1)%30==0:
                    offer.update(permit=int(q['paid']>0),reserve=q['time']//60)
                if day%13==0:
                    offer['endorsement']=int(q['paid']>=q['count']//2)
                writes.extend((site,k,v,day) for k,v in offer.items())
            db.executemany('insert into changes values(?,?,?,?)',((t,i,k,v) for i,k,v,t in writes))
            db.executemany('insert or replace into facts values(?,?,?,?)',writes)
            if self.kind==D:
                self.refresh(writes)
            projection=key(self.read())
            additions=extra(self) if extra else ()
            seal=key((prior,day,request,writes,projection,additions,conflicts))
            db.execute('insert into batch values(?,?,?,?,?)',(day,prior,seal,request,projection))
            if interrupt:
                interrupt('before')
            db.execute('commit')
            if interrupt:
                interrupt('after')
            work.update(commits=1,discarded=len(conflicts),no_approach=unexerted,preparations=actors,barriers=1)
            return seal
        except BaseException:
            if db.in_transaction:
                db.execute('rollback')
            raise

    def attest(self):
        q=self.db.execute
        last,head=self.state()
        before=key(self.read())
        if self.kind==D:
            self.db.execute('begin immediate')
            self.refresh((),cold=True)
            self.db.execute('commit')
        else:
            require(self.groups(replay=True)==self.groups(),'cold tables')
        require(before==key(self.read())==q('select edges from batch where day=?',(last,)).fetchone()[0],
                'cold rebuild drift')
        require(q('select sum(credit) from activity').fetchone()==
                q('select sum(paid) from balance').fetchone(),'conservation')
        return dict(day=last,head=head,edges=before,
                    receipts=q('select count(*) from activity').fetchone()[0],
                    balance=key(q('select * from balance order by actor').fetchall()),
                    charges=key(q('select * from conflicts order by day,actor').fetchall()),
                    custody=key(q('select actor,day,seal from custody order by actor').fetchall()))
