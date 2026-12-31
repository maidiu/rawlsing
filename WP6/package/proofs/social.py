"""Between-person selection and within-person change at matched opportunities."""
from itertools import product
from .fixtures import *
from dunya_wp4.ledger import Ledger,Stock
from .ledger_wp4 import CASH


def panel():
    w=Room()
    people=('a','b','c','d')
    for i,a in enumerate(people):
        train(w,a,'work',i%2,items=2)
    v=scene('work',('retain','share'))
    first={a:w.act(a,v).words for a in people}
    retained=('a','b','d')
    # One entrant encounters a competing way to work. The two others retain the old route.
    for j in range(3):
        s=w.act('b',route('post',('help',)))
        u=w.see(route('work',('p'+str(j),'q'+str(j)),1,cues=('near',)),(s.at,))
        w.act('a',u)
    after={a:w.act(a,replace(v,milieu=('near',))).words for a in retained}
    def n(data,who):
        return sum(data[x]==('share',) for x in who)
    counts=(n(first,people),n(first,retained),n(after,retained))
    check(first['a']!=after['a'] and counts==(2,2,3),'within-person contrast')
    return dict(entrants=first,retained=retained,observed=after,
                totals=counts,missing_bounds=[counts[-1],counts[-1]+1],seal=attest(w))


def circuit(limit,minimum=1):
    w=Room()
    bank=Ledger([('shared',CASH,6)])
    history=[]
    for turn in range(5):
        member=w.act('member',route('h',('bring',),handles=() if not bank.balances['shared',CASH] else None))
        if member.made:
            bank.post(member.at,[('shared','desk',CASH,1)])
        amount=min(limit,bank.balances['shared',CASH])
        claim=w.act('desk',route('office',('draw',)),allowed=amount>0 and member.made)
        if claim.made:
            bank.post(claim.at,[('shared','desk',CASH,amount)])
        renewal=w.act('desk',route('public',('return',)),allowed=member.made and bank.balances['shared',CASH]>=minimum)
        if renewal.made:
            bank.post(renewal.at,[('desk','shared',CASH,1)])
        history.append((member.made,claim.made,renewal.made,bank.balances['shared',CASH]))
    return history


def split():
    w=Room()
    for place,side in (('public',0),('closed',1)):
        train(w,'a',place,side,items=2)
    ask=w.act('b',route('h',('query',)))
    results=[]
    for place in ('public','closed'):
        u=scene(place,('serve','keep'))
        s=w.act('a',w.see(u,(ask.at,)) if place=='public' else u)
        results.append((s.words,s.effort,receipt(w,s).motion.parents))
    check(results[0][0]!=results[1][0] and results[0][1]==results[1][1],'cross-domain')
    return results


def interruption(locked,supervised):
    w=Room(origins={'a':Bounds(initial=48)})
    train(w,'a','home')
    train(w,'a','post')
    w.act('a',route('home',('wrong',),cues=('x',)),strain=(0,2,2) if locked else ())
    w.act('b',route('else',('door',)))
    for i in range(6):
        w.act('a',scene('home',('x',),('x',)))
        if supervised:
            v=scene('home',('post.0.0',),('x',),access=(3,))
            w.act('a',v,proposal=packet(w,'a',v,(3,0,1)))
        else:
            w.act('a',scene('home',('post.0.0',),('x',)))
    b=w.book.germ('a').bounds
    return [b.wear,b.tail,b.burst,attest(w)]


def trajectories():
    a,b,c=circuit(0),circuit(2),circuit(2,0)
    check(a[-1][0] and not b[-1][0] and b[-1][-1]==0 and c[-1][0],'succession')
    arms=[interruption(x,y) for x,y in product((False,True),repeat=2)]
    check(arms[3][0]-arms[2][0]>arms[1][0]-arms[0][0],'interaction')
    return dict(selection=panel(),renewal=[a,b,c],coexistence=split(),interaction=arms)


if __name__=='__main__':
    print(trajectories())
