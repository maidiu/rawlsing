"""One durable writer per branch. The journal contains complete local replay inputs."""
from dataclasses import dataclass, replace
import json
import sqlite3
from astra_wp4 import digest, encode, View
from .ledger import Debt, Ledger, Quantity, Stock, require
from .world import Room


def frozen(x):
    return tuple(map(frozen,x)) if isinstance(x,list) else x


def view(raw):
    data={k:frozen(x) for k,x in raw.items()}
    data['sites']=tuple(view(x) for x in data['sites'])
    return View(**data)


@dataclass(frozen=True)
class Offer:
    source: str
    scope: str
    opens: int
    expires: int
    issuer: str
    use: str
    uncertainty: tuple = ()
    rivals: tuple = ()


@dataclass(frozen=True)
class Fact:
    thing: str
    edition: int
    use: tuple
    exclude: tuple = ()
    redirect: tuple = ()
    sell: tuple = ()
    retain: tuple = ()
    renew: tuple = ()
    expires: int = 100000
    refusal_cost: int = 0
    predecessor: tuple = ()
    enforced_until: int | None = None
    fine_legs: tuple = ()
    sanction_strain: tuple = ()
    cue: str = ''

    def __post_init__(self):
        require(self.enforced_until is None or type(self.enforced_until) is int,'charter clock')
        require(type(self.cue) is str,'charter cue')
        if self.sanction_strain:
            require(len(self.sanction_strain)==3 and
                    all(type(n) is int and n>=0 for n in self.sanction_strain) and
                    self.sanction_strain[1]>=max(self.sanction_strain),'charter strain')

    def enforced(self,at):
        return at < self.expires and (self.enforced_until is None or at < self.enforced_until)

    def present(self,face,at):
        if not self.cue or not self.enforced(at):
            return face
        def mark(v):
            return v if self.cue in v.milieu else replace(v,milieu=v.milieu+(self.cue,))
        if face.sites:
            return replace(face,sites=tuple(mark(u) for u in face.sites))
        return mark(face)

    def permits(self,who,at):
        return at<self.expires and who in self.use and who not in self.exclude


@dataclass(frozen=True)
class Claim:
    actor: str
    local: str
    item: str
    priority: int
    start: int
    end: int
    face: View
    legs: tuple = ()
    consent: tuple = ()
    tender: tuple = ()
    recognizes: bool = True
    continuation: str = ''
    exchange: str = ''
    proof: str = ''
    observed_version: int | None = None
    draw: int = 1

    @classmethod
    def restore(cls,row):
        fields={k:frozen(x) for k,x in row.items()}
        fields['face']=view(fields['face'])
        return cls(**fields)


class Writer:
    def __init__(self,path,opening,facts,offer,scope=('synthetic','main'),*,stocks=None,debts=None):
        # Optional mappings bind a physical stock to a fact and a debt to its payer.
        require(offer.use and offer.scope and offer.source and offer.issuer,'offer')
        self.db=sqlite3.connect(path,isolation_level=None)
        self.db.execute('pragma synchronous=FULL')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS origin(scope TEXT PRIMARY KEY, seal TEXT);
        CREATE TABLE IF NOT EXISTS terms(scope TEXT PRIMARY KEY, opening BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS journal(scope TEXT,cut INTEGER,event TEXT,request BLOB,
            before_hash TEXT, result BLOB,seal TEXT,PRIMARY KEY(scope,event),UNIQUE(scope,cut));
        CREATE TABLE IF NOT EXISTS keys(scope TEXT,kind INTEGER,k BLOB,payload BLOB,
            PRIMARY KEY(scope,kind,k));
        """)
        self.scope=encode(scope)
        self.opening=tuple(opening)
        self.facts={x.thing:x for x in facts}
        require(len(self.facts)==len(facts),'ambiguous binding')
        self.offer=offer
        try:
            self._open_terms(stocks,debts)
            self.reopen()
        except BaseException:
            self.db.close()
            raise

    def _open_terms(self,stocks,debts):
        # Store the immutable starting terms, never a pointer to a caller's mutable Stock.
        # Bind both the terms and the charter to the same origin seal.
        db=self.db
        db.execute('begin immediate')
        try:
            prior=db.execute('select opening from terms where scope=?',(self.scope,)).fetchone()
            old=json.loads(prior[0]) if prior else {'stocks':{},'debts':{}}
            raw=encode(dict(stocks=old['stocks'] if stocks is None else dict(stocks),
                            debts=old['debts'] if debts is None else dict(debts)))
            require(not prior or prior[0]==raw,'foreign terms')
            terms=json.loads(raw)
            self._stocks={k:Stock(**v) for k,v in terms['stocks'].items()}
            for k,s in self._stocks.items():
                require(k in self.facts and all(type(x) is int and x>=0
                        for x in (s.capacity,s.remaining,s.flow,s.clock))
                        and s.remaining<=s.capacity,'stock origin')
            self.debts={}
            for actor,row in terms['debts'].items():
                d=Debt(**dict(row,principal=Quantity(**row['principal'])))
                require(actor and type(d.origin) is int and type(d.maturity) is int
                        and d.principal.amount>=0,'debt origin')
                d.due(d.origin)
                self.debts[actor]=d
            self.root=digest((self.opening,self.facts,self.offer,terms))
            db.execute('insert or ignore into origin values(?,?)',(self.scope,self.root))
            require(db.execute('select seal from origin where scope=?',(self.scope,)).fetchone()
                    ==(self.root,),'foreign origin')
            db.execute('insert or ignore into terms values(?,?)',(self.scope,raw))
            db.execute('commit')
        except BaseException:
            db.execute('rollback')
            raise

    def reopen(self):
        row=self.db.execute('select opening from terms where scope=?',(self.scope,)).fetchone()
        require(row==(encode(dict(stocks=self._stocks,debts=self.debts)),),'changed terms')
        self.stocks={k:replace(s) for k,s in self._stocks.items()}
        self.shortfalls={}
        self.ledger=Ledger(self.opening)
        self.room=Room()
        self.cut=self.at=0
        self.head=self.root
        self.busy=[]
        self.heads={}
        self.renewals={}
        for cut,event,request,prior,result,seal in self.db.execute(
                'select cut,event,request,before_hash,result,seal from journal where scope=? order by cut',
                (self.scope,)):
            require(cut==self.cut+1 and prior==self.head,'broken chain')
            data=json.loads(request)
            out,keys=self._resolve(event,data['at'],tuple(Claim.restore(c) for c in data['claims']))
            require(result==encode(out) and seal==digest((prior,data,out)),'replay divergence')
            for kind,k,payload in keys:
                row=self.db.execute('select payload from keys where scope=? and kind=? and k=?',
                                    (self.scope,kind,encode(k))).fetchone()
                require(row==(encode(payload),),'key mismatch')
            self.head=seal

    def _resolve(self,event,at,claims):
        require(self.at<=at and self.offer.opens<=at<self.offer.expires,'closed cut')
        require(len({c.actor for c in claims})==len(claims)>0,'duplicate locus')
        require(len({c.priority for c in claims})==len(claims),'priority requires a warrant')
        before=self.head
        keys,results=[],[]
        require(all(c.item in self.facts and type(c.draw) is int and c.draw>0
                    for c in claims),'stock claim')
        faces={c.actor:self.facts[c.item].present(c.face,at) for c in claims}
        for stock in self.stocks.values():
            stock.take(at,0)
        # Capture all surfaces before changing a single fact. Resolve by declared physical priority.
        choices={a:self.room.book.ask(a,v) for a,v in faces.items()}
        issued={a for a,m in choices.items() if m.words}
        # Consent is insufficient when the other party lacks stock or permission.
        # Price/exchange groups are resolved once at the first authorized priority.
        available=self.ledger.balances.copy()
        required={}
        granted=set()
        considered=set()
        for c in claims:
            f=self.facts[c.item]
            require(c.observed_version is None or c.observed_version==f.edition,'stale fact')
            require(type(c.start) is int and type(c.end) is int and
                    all(type(v) is int for v in (at,c.priority)),'clock or priority')
            if c.exchange:
                required.setdefault(c.exchange,[]).append(c)
        for c in sorted(claims,key=lambda c:c.priority):
            if c.actor in considered:
                continue
            group=required.get(c.exchange,[c])
            actors={x.actor for x in group}
            considered.update(actors)
            if c.exchange:
                require(len(group)>1 and all(set(x.consent)==actors-{x.actor} for x in group),
                        'incomplete exchange')
            if not all(x.actor in issued and self.facts[x.item].permits(x.actor,at)
                       and set(x.consent)<=issued for x in group):
                continue
            legs=tuple(leg for x in group for leg in x.legs)
            if not self.ledger.can(legs):
                continue
            trial=available.copy()
            for src,dst,unit,n in legs:
                trial[src,unit]-=n
            if any(n<0 for n in trial.values()):
                continue
            # No partial draw when another leg in the same exchange loses.
            draws={}
            for x in group:
                if x.item in self.stocks:
                    draws[x.item]=draws.get(x.item,0)+x.draw
            if any(n>self.stocks[k].remaining for k,n in draws.items()):
                continue
            for k,n in draws.items():
                self.stocks[k].take(at,n)
            available=trial
            granted.update(actors)
        # Reserve all physical inputs before recognizing any monetary claim.
        for c in sorted(claims,key=lambda c:c.priority):
            if c.actor in granted:
                self.ledger.post(at,c.legs)
        for c in sorted(claims,key=lambda c:c.priority):
            who=c.actor
            f=self.facts[c.item]
            ask=choices[who]
            require(c.start>=at and c.end>c.start and c.end-c.start>=ask.motion.effort,'interval')
            require(not any(a==who and lo<c.end and c.start<hi for a,lo,hi in self.busy),
                    'overlapping time')
            require(all(src==c.item or src==who for src,*_ in c.legs),'unwarranted source')
            require(all(src==who or src==c.item for src,*_ in c.tender),'unwarranted payment')
            keys.append((3,(self.cut,who,c.local),(c.item,c.start,c.end,f.edition)))
            made=who in granted
            accepted=bool(made and c.recognizes and self.ledger.can(c.tender))
            if accepted:
                self.ledger.post(at,c.tender)
            sanctioned=made and f.enforced(at) and bool(f.fine_legs or f.sanction_strain)
            strain=f.sanction_strain if sanctioned else ()
            fines=f.fine_legs if sanctioned else ()
            require(all(src==who for src,*_ in fines),'foreign fine')
            paid=bool(fines and self.ledger.can(fines))
            if paid:
                self.ledger.post(at,fines)
            effect=[]
            if made and c.item in self.stocks:
                keys.append((2,(event,0,c.local,c.item,0,who),
                             (self.cut,self.cut+1,c.draw,at)))
                keys.append((4,(c.item,(c.start,c.end),(event,0,who,0)),c.draw))
            for phase,enabled,legs in ((1,made,c.legs),(2,accepted,c.tender),(3,paid,fines)):
                if enabled:
                    for ordinal,leg in enumerate(legs):
                        src,dst,unit,n=leg
                        keys.append((2,(event,phase,c.local,dst,ordinal,who),
                                     (self.cut,self.cut+1,leg,0)))
                        keys.append((4,((src,unit),(c.start,c.end),(event,phase,who,ordinal)),n))
                        effect.append((phase,leg))
            if ask.motion.effort:
                self.busy.append((who,c.start,c.end))
            s=self.room.act(who,faces[who],key=c.item,allowed=made,strain=strain)
            require(s.effort==ask.motion.effort and s.made==made,'changed attempt')
            old=self.heads.get(who,0)
            self.heads[who]=old+1
            keys.append((5,(who,old+1),(old,event,s.at,faces[who],s,strain)))
            if made and c.continuation and who in f.renew:
                ver=self.renewals.get(c.continuation,0)+1
                self.renewals[c.continuation]=ver
                keys.append((6,(c.continuation,ver,event),(f.thing,who,s.at)))
            results.append(dict(who=who,effort=s.effort,physical=made,accepted=accepted,
                    pending=bool(made and c.tender and not accepted),effects=effect,receipt=s.at,
                    strain=strain,sanctioned=sanctioned,unpaid_fine=() if paid else fines,
                    draw=c.draw if made and c.item in self.stocks else 0))
        self.at=at
        self.cut+=1
        keys.append((1,(event,),(self.cut,at,before,tuple(c.actor for c in claims))))
        # Compute from the actual post-settlement balance, including any paid fine.
        self.shortfalls={}
        for actor,debt in self.debts.items():
            unit=debt.principal.sort
            liquid=Quantity(unit,self.ledger.balances[actor,unit])
            self.shortfalls[actor]=debt.shortfall(at,liquid) if at>=debt.origin else 0
        return dict(cut=self.cut,at=at,settled=results,totals=self.ledger.check(),
                    stocks=self.stocks,shortfalls=self.shortfalls,
                    projection=self.room.seal()),keys

    def commit(self,event,at,claims,*,expected=None,hook=None):
        claims=tuple(sorted(claims,key=lambda x:x.actor))
        request={'at':at,'claims':claims}
        raw=encode(request)
        db=self.db
        db.execute('begin immediate')
        try:
            prior=db.execute('select request,result from journal where scope=? and event=?',
                             (self.scope,event)).fetchone()
            if prior:
                require(prior[0]==raw,'conflicting retry')
                db.execute('rollback')
                self.reopen()
                return json.loads(prior[1])
            latest=db.execute('select count(*) from journal where scope=?',(self.scope,)).fetchone()[0]
            if latest!=self.cut:
                self.reopen()
            require(expected is None or expected==self.cut,'stale cut')
            before=self.head
            out,keys=self._resolve(event,at,claims)
            seal=digest((before,request,out))
            db.execute('insert into journal values(?,?,?,?,?,?,?)',
                       (self.scope,self.cut,event,raw,before,encode(out),seal))
            db.executemany('insert into keys values(?,?,?,?)',
                [(self.scope,k,encode(key),encode(value)) for k,key,value in keys])
            if hook:
                hook('before')
            db.execute('commit')
            self.head=seal
            if hook:
                hook('after')
            return json.loads(encode(out))
        except BaseException:
            if db.in_transaction:
                db.execute('rollback')
            self.reopen()
            raise

    def close(self):
        self.db.close()
