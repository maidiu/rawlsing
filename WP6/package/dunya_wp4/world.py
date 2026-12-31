"""Synthetic two-pass encounters. Public movement precedes any reply."""
from dataclasses import dataclass, replace
from astra_wp4 import Chronicle, Result, View, digest
from .ledger import require


def scene(place,items=(),cues=(),**kw):
    return View(kw.pop('x',()),kw.pop('y',()),tuple(cues),place=place,matter=tuple(items),**kw)


def route(place,items,slot=0,source=-1,track=None,**kw):
    return scene(place,items,track=track or '.'.join(items),moves=((source,slot),),**kw)


@dataclass(frozen=True)
class Surface:
    at: int
    actor: str
    words: tuple
    effort: int
    made: bool
    changes: tuple
    place: str


class Room:
    """Resolve an encounter and publish only settled surfaces. No evaluator callback."""
    def __init__(self,**options):
        self.book=Chronicle(**options)
        self.public=[]
        self.level={}
        self.clock={}
        self.last={}

    def see(self,v,refs,echo=()):
        words=tuple(x for i in refs for x in self.book.project(i))
        return replace(v,seen=tuple(refs),echo=tuple(echo),beside=words)

    def act(self,who,v,key='d',gain=1,*,allowed=True,feeds=(),strain=(),
            changes=(),after=None,proposal=None):
        ask=self.book.ask(who,v,feeds,proposal)
        made=bool(ask.motion.effort and ask.words and allowed)
        u=ask.view
        moves=list(changes)
        if key and made and key not in u.local:
            moves.append((key,0,gain))
        for k in u.local:
            if not any(row[0]==k for row in moves):
                before=self.level.get((who,k),0)
                moves.append((k,before,before+(gain if made and key==k else 0)))
        y=Result(made,tuple(strain),u.sample if after is None else after,tuple(moves))
        r=self.book.commit(who,v,y,feeds,proposal,ask)
        for k,_,n in moves:
            if k in u.local:
                self.level[who,k]=n
        at=len(self.public)+1
        s=Surface(at,who,self.book.project(at),ask.motion.effort,made,
                  tuple(row for row in moves if row[0] in u.local and u.outward),u.place)
        self.public.append(s)
        self.last[who]=at
        self.clock[who]=self.clock.get(who,0)+(u.ticks or max(1,s.effort))
        return s

    def encounter(self,initiator,call,other,reply,heard=True):
        a=self.act(initiator,call)
        if heard and a.words:
            reply=self.see(reply,(a.at,))
        return a,self.act(other,reply)

    def seal(self):
        return digest(self.public)
