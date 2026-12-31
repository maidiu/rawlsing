from fractions import Fraction
from .fixtures import *
from .development import redirect,transfer,reserve,feast,depletion
from .histories import synchrony
from astra_wp4.contention import directions
from astra_wp4.linking import compare


def gates():
    w=Room()
    train(w,'a','p')
    for i in range(2):
        w.act('a',route('p',(str(i),),cues=('risk',str(i))),strain=(0,5-i,3))
    def probe(cues):
        return w.book.ask('a',scene('p',('x',),cues)).words
    check(not probe(('risk',)) and probe(('0',)),'intersection')
    w.act('a',route('p',('warm',),cues=('risk','guard')),strain=(2,2,0))
    check(probe(('risk','guard')),'exception')
    w.act('a',route('p',('hurt',),cues=('risk','guard')),strain=(0,3,3))
    check(not probe(('risk','guard')) and probe(('guard',)),'failed exception')
    for who in ('q','z'):
        w.act(who,route('post',(who,),local=('d',)),key='d',gain=-1 if who=='q' else 1)
    v=w.see(scene('p',('x',),('new',),local=('d',),budget=0),(w.last['q'],),(0,))
    w.act('a',v,key=None)
    check(not probe(('new',)),'public loss')
    v=w.see(scene('p',('x',),('new','plus'),local=('d',),budget=0),(w.last['z'],),(0,))
    w.act('a',v,key=None)
    check(probe(('new','plus')),'public exception')
    return attest(w)


def dry():
    w=Room()
    train(w,'a','p',cues=('hall',))
    w.act('b',route('post',('go',)))
    w.act('a',scene('p',('x',),('hall','lock')),key=None)
    check(not w.book.ask('a',scene('p',('x',),('hall','lock'))).words,'novel cue')
    v=scene('p',('x',),('hall',))
    s=w.act('a',v,key=None)
    r=receipt(w,s)
    check(r.motion.openings[0].yield_ratio==Fraction(2,3),'dilution')
    w.act('a',v,key=None)
    check(not w.book.ask('a',v).words,'persistent dry run')
    return attest(w)


def recursion():
    w=Room()
    a=w.act('a',scene('p',('a','b','c'),outward=False,attend=(0,1,2)))
    check(not a.words and not w.book.germ('a').centers,'private')
    refuse(lambda:w.act('q',scene('q'),feeds=(a.at,)))
    v=scene('q',('a','c'),outward=False,access=(1,))
    before=digest(w.book.stream)
    p=packet(w,'a',v,(1,0,1))
    check(before==digest(w.book.stream),'interpret')
    refuse(lambda:w.book.ask('a',v,proposal=packet(w,'a',v,(1,1,2))))
    refuse(lambda:w.book.ask('a',v,proposal=packet(w,'a',v,(1,0,1),(1,0,1))))
    s=w.act('a',v,proposal=p)
    check(not receipt(w,s).motion.alternatives and not s.words,'partial')
    pair_cuts=packet(w,'a',v,(1,0,1),(1,2,3))
    s=w.act('a',v,proposal=pair_cuts)
    check(receipt(w,s).issued==('a','c') and not w.book.project(s.at),'slicing')
    w.act('q',route('r',('n',)))
    a=w.act('a',route('t',('f','g'),outward=False))
    b=w.act('a',route('t',('f','g'),1,0,outward=False),feeds=(a.at,))
    check(not b.words and receipt(w,b).issued==('g',),'own return')
    return attest(w)


def local():
    seq=[]
    for off in [0,9]:
        w=Room()
        train(w,'a','p')
        for _ in range(off):
            w.act('b',scene('else',ticks=5))
        for _ in range(4):
            w.act('a',scene('p',('d',),handles=()))
        v=scene('p',('x',),x=(0,),y=(0,))
        r=receipt(w,w.act('a',v))
        seq.append((r.motion.openings[0].gap,r.motion.openings[0].reach))
    check(seq==[(4,1)]*2,'foreign clock')
    w=Room()
    a=w.act('a',route('hall',('ask',)))
    b=w.act('b',w.see(route('hall',('reply',)),(a.at,)))
    c=w.act('c',route('hall',('say',)))
    v=w.see(scene('hall',('q','r'),x=(0,0),y=(0,0)),(b.at,c.at),(a.at,0))
    w.act('a',v)
    refuse(lambda:w.book.ask('a',replace(v,echo=(a.at,a.at))))
    x=route('hall',('a',),ticks=3,held=1,access=(1,))
    y=route('hall',('b',),ticks=3,rest=1)
    w.act('a',scene('room',sites=(x,y),ticks=3))
    refuse(lambda:w.book.ask('a',scene('room',sites=(x,x),ticks=3)))
    return [seq,attest(w)]


def reversal():
    w=Room()
    for i,n in enumerate((-1,-1,100)):
        w.act('a',route('p',('tool',str(i)),slot=1),key='k',gain=n,
              changes=((str(i),0,1),))
    series=tuple(directions(tuple(e.receipt for e in w.book.stream)))
    check(series[-1][1]==1 and series[-1][-2:]==(98,-1),'magnitude')
    w.act('a',route('p',('tool','4')),allowed=False)
    a=w.act('a',scene('p',('tool','new')),gain=-200,key='k')
    r=receipt(w,a)
    check(a.made and r.bounds.error==1,'error healing')
    b=w.book.ask('a',scene('p',('tool','other')))
    check(b.motion.openings[0].reversed,'local reversal')
    return [series,attest(w)]


def geometry():
    w=Room(origins={'a':Bounds(initial=48)})
    for i,x in enumerate((1,2,1,2,3)):
        shift=int(i>=2)
        w.act('a',route('q',(str(i),),load=x,sample=(x+shift,)),after=(shift,))
    g=w.book.germ('a')
    c=g.centers[1]
    v=scene('q',('x',),sample=(5,))
    d,window=g.window_distance(c,v)
    check(g.distance(c,v) is None and d==4,'window')
    check(g.rate(window,v,d)==4,'post settlement')
    return [d,window.measurements,attest(w)]


def bridge():
    w=Room()
    views=[]
    for i in range(3):
        p=str(i)
        train(w,'a',p,cues=('same',),gain=-1 if i==2 else 1)
        v=scene(p,('sign',),('same',))
        views.append(v)
        w.act('a',v,gain=-1 if i==2 else 1)
    g=w.book.germ('a')
    a=compare(g,views,{3:(('d',1),),6:(('d',1),),9:(('d',-1),)})
    b=compare(g,views,{3:(('d',-1),),6:(('d',-1),),9:(('d',1),)})
    check(a[1]==b[1]==Fraction(1,3) and a[2]==1 and b[2]==0,'adequacy')
    check(compare(g,views[:1],{})[1:] == (None,None),'one room')
    return [a,b]


def disturbance():
    rows=[]
    for anchors,support in ((('x','y'),False),((),False),((),True)):
        w=Room()
        for p in ('x','y'):
            train(w,'a',p)
            w.act('a',scene(p,('ok',)))
            w.act('a',scene(p,('again',)))
        s=w.act('b',route('t',('song',)))
        v=scene('new',anchors=anchors)
        if support:
            v=w.see(replace(v,intervals=(1,3,1)),(s.at,))
        r=receipt(w,w.act('a',v))
        rows.append(r.bounds.error)
    check(rows[1]>rows[2]==rows[0]==0,'anchors')
    return rows


def energy():
    w=Room()
    train(w,'a','p',ticks=4,rest=2)
    for i in range(54):
        s=w.act('a',scene('p',(str(i),),ticks=4,rest=2,focal=(0,)))
    b=receipt(w,s).bounds
    check(b.wear==b.burst==b.wake==b.residual_width==0 and b.width>1,'ease')
    peer=w.act('b',route('hall',('yes',)))
    r=receipt(w,w.act('a',w.see(scene('p',('go',)),(peer.at,)),strain=(4,5,0)))
    check(r.bounds.excess==4,'restoration')
    return [b.width,r.bounds.excess,attest(w)]


def seam():
    rows=[]
    for trained in (False,True):
        w=Room()
        w.act('a',route('x',('ask',)))
        prior=digest(w.book.germ('a').history.copy())
        for i in range(2):
            v=route('h',(str(i),),outward=False) if trained else scene('h',(str(i),),outward=False)
            w.act('b',v)
        check(digest(w.book.germ('a').history.copy())==prior,'off channel')
        s=w.act('b',scene('h',('reply',)))
        u=scene('post')
        w.act('a',w.see(u,(s.at,)) if s.words else u)
        rows.append([prior,s.words,receipt(w,w.public[-1]).view.beside])
    check(rows[0][0]==rows[1][0] and not rows[0][2] and rows[1][2]==('reply',),'two step')
    return rows


def run():
    return {f.__name__:f() for f in (local,recursion,gates,dry,reversal,geometry,
                                      bridge,disturbance,energy,seam)}


if __name__=='__main__':
    print(digest(run()))
