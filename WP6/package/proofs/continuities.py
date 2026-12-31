from .fixtures import *
from dunya_wp4.ledger import Ledger
from .ledger_wp4 import CASH


def household(change):
    w=Room()
    L=Ledger([('office',CASH,20)])
    names=('law','clinic')
    for person in names:
        w.act('giver',route('home',('serve',)))
        w.act(person,scene('home',('touch',),local=('k',)),changes=(('k',0,1),))
        train(w,person,'career',items=2,slot=int(person=='clinic')^int(change))
    rows={}
    for person in names:
        x=w.act(person,scene('career',('bargain','decline')))
        if x.words==('bargain',):
            L.post(x.at,[('office',person,CASH,10)])
            y=w.act(person,route('shift',('work',),ticks=8,held=7))
        else:
            y=w.act(person,route('home',('provide',),ticks=8,held=3,rest=4))
        rows[person]=(x.words,y.place,receipt(w,y).bounds.reserved,L.balances[person,CASH])
    return rows,attest(w)


def art(available):
    w=Room()
    L=Ledger([('buyer',CASH,12)])
    for p in ('studio','hall','sale','speech'):
        train(w,'p',p)
        for i in range(2):
            w.act('p',scene(p,(f'step{i}',)))
    w.act('b',route('gate',('closed',)))
    r=w.act('p',scene('new',anchors=()))
    w.act('p',route('hall',('piece',),cues=('veto',)),strain=(0,3,3))
    s=w.act('p',scene('hall',('work',),('veto',)))
    a=w.act('p',scene('studio',('work',),handles=None if available else ()))
    if not a.made:
        product=w.act('p',scene('sale',('print',)))
        if product.made:
            buy=w.act('b',w.see(route('market',('pay',)),(product.at,)))
            if buy.made:
                L.post(buy.at,[('buyer','p',CASH,12)])
    say=w.act('p',scene('speech',('critique',)))
    return [receipt(w,r).motion.shock,s.words,a.words,L.balances['p',CASH],say.words,attest(w)]


def ordinary(delay,reply):
    w=Room(limit=3)
    train(w,'p','contest')
    train(w,'p','help')
    w.act('p',route('contest',('risk',),cues=('warning',)),strain=(0,2,2))
    small=[]
    for day in range(delay):
        w.act('p',scene(str(day),('routine',),ticks=2,rest=1))
        if day%30==0:
            ask=w.act('q',route('desk',('ask',)))
            u=scene('help',('carry',),handles=None if reply else ())
            small.append(w.act('p',w.see(u,(ask.at,))).made)
    x=w.act('p',scene('contest',('say',),('warning',)))
    y=w.act('p',scene('contest',('say',)))
    return [sum(small),len(small),x.words,y.words,attest(w)]


def cases():
    a,b=[household(flag) for flag in (False,True)]
    check(a[0]['law']==b[0]['clinic'] and a[0]['law']!=b[0]['law'],'earner')
    c,d=[art(flag) for flag in (False,True)]
    check(c[0]==d[0]>0 and not c[1] and c[3]>d[3] and c[4]==d[4] and d[2],'loss')
    e,f=[ordinary(120,flag) for flag in (False,True)]
    check(e[0]==0<f[0] and not e[2] and e[3]==f[3] and f[3],'ordinary')
    return {'AC-A':[a,b],'AC-D':[c,d],'AC-E':[e,f]}
