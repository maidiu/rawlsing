"""Independent read-only projections never mutate a Chronicle."""
from .fixtures import *
from astra_wp4.history import varied
from astra_wp4 import encode
from .ledger_wp4 import CASH
from dunya_wp4.writer import Claim,Fact,Writer,Offer
from tempfile import TemporaryDirectory
from pathlib import Path


def surgery():
    w=Room()
    train(w,'m','desk')
    w.act('a',route('h',('post',)))
    g=w.book.germ('m')
    c=g.centers[1]
    base=digest(w.book.stream)
    def read(exercise):
        return varied([g.history[i] for i in exercise],c.span[0])
    result=[read(c.exercise),read(c.exercise[1:]),read(c.exercise)]
    check(result[0] and not result[1] and result[0]==result[2] and base==digest(w.book.stream),
          'projection removal')
    return result,base


def abduction():
    # The only common response is synthetic. It stays outside the work opportunities.
    common=('same statement',)
    profiles=[]
    for k,name in enumerate(('Tariq','Khalil','Faris')):
        with TemporaryDirectory() as td:
            path=Path(td)/'local.sqlite'
            def new():
                return Writer(path,(),[Fact('h',1,(name,'peer'))],Offer('constructed','local',0,9,'site','test'))
            w=new()
            for t in range(2):
                marks=tuple(str(t)+str(i) for i in range(3))
                claims=(Claim(name,'local','h',1,t,t+1,route('desk',marks,k)),
                        Claim('peer','post','h',0,t,t+1,route('side',('go',))))
                w.commit('day'+str(t),t,claims)
            w.close()
            w=new()
            v=scene('desk',('x','y','z'))
            result=w.room.book.ask(name,v)
            check(result.words and common[0].encode() not in encode(w.room.book.stream),'report leak')
            profiles.append((name,result.words,w.head))
            w.close()
    check(len({p[1] for p in profiles})==3,'collapsed possibilities')
    return dict(public_digest=digest(common),origins=profiles)


def continuity():
    w=Room()
    train(w,'m','site')
    a=w.act('m',scene('site',('task',)))
    prior=receipt(w,a).bounds
    for i in range(4):
        w.act('q',route('post',(str(i),),ticks=60,rest=30))
    after=w.book.germ('m').bounds
    rest(w,'m',10)
    check(prior==after and w.book.germ('m').bounds.wake<after.wake,'remote healing')
    return [prior.wake,after.wake,w.book.germ('m').bounds.wake,attest(w)]
