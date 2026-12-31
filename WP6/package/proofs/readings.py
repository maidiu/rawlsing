"""Ex-post contrasts. The names below are absent from both execution packages."""
from .fixtures import *
from .development import depletion, transfer, feast, reserve, finite, redirect, flash
from .seams import recursion


def switch(release):
    w=Room()
    train(w,'p','own',key='k',cues=('steady',))
    train(w,'p','other',key='k')
    w.act('b',route('post',('cut',)))
    w.act('p',route('own',('test',),cues=('block',)),key='k',strain=(0,4,4))
    a=w.act('p',scene('own',('old',),('block',)),key='k')
    b=w.act('p',scene('other',('new',)),key='k',strain=(4,4,0))
    v=scene('own',('x',),('steady',) if release else ('block',))
    c=w.act('p',v,key='k')
    return [a.words,b.words,c.words,receipt(w,b).bounds.tail,receipt(w,a).bounds.tail,attest(w)]


def intensity(supply):
    w=Room(origins={'a':Bounds(floors=(('k',4),))})
    w.act('b',route('r',('bring',)),allowed=bool(supply))
    w.act('a',scene('r',local=('k',)),changes=(('k',0,supply),))
    train(w,'a','p',key='k')
    train(w,'a','q',key='d',cues=('known',))
    data=[]
    for i in range(3):
        u=scene('p',(str(i),))
        v=scene('q',(str(i+1),),('known',))
        s=w.act('a',scene('either',sites=(u,v)),key=None,changes=(('r',0,1),))
        data.append(s.place)
    return data.count('p'),data,attest(w)


def disappearance(destroy):
    w=Room()
    train(w,'a','tool')
    stock={'unique':1}
    if w.act('b',route('yard',('melt',)),allowed=destroy).made:
        stock.pop('unique')
    denied=w.act('a',scene('tool',('unique',),handles=()))
    s=w.act('a',scene('tool',('unique',),handles=tuple(stock)))
    return [denied.words,s.words,tuple(stock),attest(w)]


def run():
    a,b=switch(True),switch(False)
    check(not a[0] and a[1] and a[2] and not b[2] and 0<a[3]<a[4] and b[3:5]==a[3:5],'compensation')
    c,d=intensity(0),intensity(4)
    check(c[0]>d[0],'intensification')
    e,f=disappearance(True),disappearance(False)
    check(not e[1] and f[1],'destroyed')
    return dict(inhibition=[a,b],redirection=[redirect(True,True),redirect(False,False)],
        intensification=[c,d],exhaustion=[depletion(False),depletion(True)],compensation=[a,b],
        enclosure=[finite(0,1,1),finite(0,1,0)],transformation=[recursion(),flash()],
        surpassing=[transfer(('a','b','a')),transfer(('a','b','c'))],
        irreversible_loss=[e,f],reconstitution=[reserve(1,1,1),reserve(1,0,1)])
