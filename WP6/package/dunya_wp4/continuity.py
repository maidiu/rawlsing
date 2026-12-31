"""Versioned dependencies on material support and dated public events."""
from dataclasses import dataclass
from .ledger import require
from .world import scene


@dataclass(frozen=True)
class Transfer:
    source: str
    destination: str
    event: int
    prior: str
    active_from: int
    expires: int


class Custody:
    def __init__(self,room):
        self.room=room
        self.terms={}
        self.revoked=set()

    def install(self,name,term):
        require(name not in self.terms and 0<term.event<=len(self.room.public),'event')
        s=self.room.public[term.event-1]
        require(s.actor==term.source and s.made and s.words and term.event<=term.active_from<
                term.expires,'enactment')
        if term.prior:
            require(self.holder(term.prior,term.event)==term.source,'authority')
        self.terms[name]=term

    def holder(self,name,at):
        r=self.terms[name]
        if name in self.revoked or not r.active_from<=at<r.expires:
            return None
        if r.prior and not self.holder(r.prior,at):
            return None
        return r.destination

    def revoke(self,name,by):
        require(self.terms[name].source==by,'issuer')
        self.revoked.add(name)


class Lineage:
    """Developmental intervals and exposure only. No private state or inherited skills."""
    def __init__(self,room):
        self.room=room
        self.sources=[]
        self.intervals=[]
        self.born=set()

    def begin(self,a,b):
        require(0<a.at<b.at<=len(self.room.public) and self.room.public[a.at-1] is a
                and self.room.public[b.at-1] is b and a.actor!=b.actor and a.made and b.made
                and a.place==b.place and not self.sources,'co-presence')
        self.sources=[a,b]

    def period(self,who,ticks,provision,loss):
        require(self.sources and self.sources[0].actor==who and len(self.intervals)<4
                and all(type(z) is int and z>=0 for z in (ticks,provision,loss)) and ticks>0,'period')
        debit=max(0,ticks-provision)+loss
        event=self.room.act(who,scene('h',ticks=ticks,rest=ticks//2,silent=debit))
        self.intervals.append((event.at,ticks,provision,debit))

    def deliver(self,who,quality):
        require(len(self.intervals)==4 and who not in self.room.clock and not self.born,'birth')
        debit=sum(n for _,_,_,n in self.intervals)
        event=self.room.act(who,scene('h',quality,silent=debit,local=('k',)))
        self.born.add(who)
        return event
