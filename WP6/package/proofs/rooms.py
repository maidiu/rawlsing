"""Read-only morphology from actual appearances, exertions and reply edges."""
from .fixtures import *
from dunya_wp4.metabolism import Arena


def observe(w,who):
    rows=[e.receipt for e in w.book.stream if e.receipt.view.who==who]
    carrier=dict(spans=sum(len(r.issued) for r in rows if r.view.outward),
                 intervals=sum(len(r.view.intervals) for r in rows if r.issued),
                 response=sum(sum(bool(i) for i in r.view.echo) for r in rows),
                 movement=sum(len(r.view.seen) for r in rows),
                 withdrawal=sum(not r.issued and bool(r.motion.frame) for r in rows))
    cuts=[(r,rows[i-1]) for r in rows for i,lo,hi in r.motion.cuts]
    gap=dict(citations=len(cuts),new_room=sum(a.view.place!=b.view.place for a,b in cuts),
             changed_frame=sum(a.view.milieu!=b.view.milieu for a,b in cuts),
             preserved=sum(a.issued==b.issued for a,b in cuts))
    policing={}
    for r in rows:
        if r.result.strain:
            start,peak,end=r.result.strain
            p=policing.setdefault(r.view.place,[0,0,0])
            p[0]+=peak-start
            p[1]+=end-start
            p[2]+=len(r.motion.blocked)
    framing=dict(private=sum(len(r.issued) for r in rows if not r.view.outward),
                 explicit=sum(bool(r.sources) for r in rows),
                 repeated=sum(bool(r.motion.chosen and r.motion.chosen.opening.proved)
                              and not r.sources for r in rows),
                 hidden_origin=sum(not r.view.seen and bool(r.issued) for r in rows))
    return [carrier,gap,policing,framing]


def history(x,isolated=False):
    arena=Arena(*x)
    w=Room()
    a=w.act('a',route('prior',('token',),cues=('old',)))
    for day in range(8):
        before=w.last['a']
        v=route('post',('answer',),intervals=(2,4,2))
        if w.book.project(before):
            v=w.see(v,(before,))
        b=w.act('b',v)
        arena.offer(w,'a',day,'b',day%3)
        if not isolated and arena.shelter and before in v.seen:
            reply=w.see(route('side',(str(day),),intervals=(2,4,2)),(b.at,),(before,))
            w.act('a',reply)
        if day in (2,6):
            place='side' if arena.shelter else 'hall'
            v=scene(place,('token',),cues=(str(day*arena.turnover),),access=(1,),
                    outward=arena.closure<=arena.shelter)
            w.act('a',v,proposal=packet(w,'a',v,(1,0,1)))
    return dict(vector=x,measured=observe(w,'a'),seal=attest(w))


def run():
    xs=((2,2,1,1,0),(1,2,1,1,3),(2,0,2,1,1),(2,1,1,2,0),(0,0,1,2,0),
        (0,2,0,3,1),(1,1,1,1,1),(2,0,1,1,3),(1,2,0,1,2))
    rows=[history(x) for x in xs]
    alternative=history(xs[0],True)
    check(rows[0]['measured'][0]['response']>alternative['measured'][0]['response'],
          'offstage contacts')
    check(len({digest(r['measured']) for r in rows})>=4,'no separation')
    return dict(contrasts=rows,peer_removed=alternative)
