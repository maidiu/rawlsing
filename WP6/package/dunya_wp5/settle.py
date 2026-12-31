"""One writer for public, versioned, settled facts. The local book owns all private changes."""
from dataclasses import dataclass
from astra_wp4 import digest, encode
from dunya_wp4.world import Room, route
from dunya_wp4.ledger import require


@dataclass(frozen=True)
class Event:
    scope: tuple
    at: int
    prior: str
    surface: tuple
    writes: tuple
    legs: tuple


class World(Room):
    def __init__(self,branch,**kwargs):
        super().__init__(**kwargs)
        self.scope=('U-X',branch)
        self.events=[]
        self.values={}
        self.versions={}
        self.subscribers=[]
        self.head=digest(self.scope)

    def settle(self,s,writes=(),legs=()):
        require(len(self.events)<s.at<=len(self.public) and self.public[s.at-1]==s and
                (not self.events or s.at>self.events[-1].at),'settlement order')
        require((s.made and s.words) or not (writes or legs),'no exercise')
        require(len(dict(writes))==len(writes) and all(type(x) is int for k,x in writes),
                'ambiguous fact')
        require(all(type(n) is int and n>=0 and u and a for a,u,n in legs),'burden')
        face=(s.actor,s.place,s.words,s.made,s.effort,s.changes)
        e=Event(self.scope,s.at,self.head,face,tuple(writes),tuple(legs))
        self.events.append(e)
        self.head=digest(e)
        for k,v in e.writes:
            self.values[k]=v
            self.versions[k]=e.at
        for sub in self.subscribers:
            sub.update(e)
        return e

    def issue(self,who,place,word,delta=None,legs=(),*,allowed=True,seen=(),strain=(),**kw):
        v=route(place,(word,),**kw)
        if seen:
            v=self.see(v,tuple(seen))
        s=self.act(who,v,allowed=allowed,strain=strain)
        self.settle(s,tuple((delta or {}).items()) if s.made else (),legs if s.made else ())
        return s

    def export(self):
        return encode(self.events)
