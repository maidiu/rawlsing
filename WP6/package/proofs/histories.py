"""Contrary trajectories. Labels and group summaries live only in the evaluator."""
from itertools import product
from .fixtures import *
from .development import feast,dormant,expression,reserve,transfer,finite,flash,redirect
from dunya_wp4.ledger import Ledger
from .ledger_wp4 import CASH


def substitution(mode):
    w=Room(origins={'a':Bounds(initial=48)})
    L=Ledger([('a',CASH,9)])
    for i in range(2):
        pair(w,'a','b','do',i)
    train(w,'a','pay',cues=('near',))
    units=0
    used=[]
    for i in range(9):
        x=scene('do',(f'u{i}',f'v{i}',f'w{i}'),ticks=6,rest=3)
        y=scene('pay',(f'coin{i}',),('near',),ticks=6,rest=3)
        if mode=='replace':
            s=w.act('a',scene('either',sites=(x,y),ticks=6))
        else:
            s=w.act('a',x)
        t=w.act('b',w.see(route('service',('help',),ticks=6,rest=3),(s.at,)))
        if t.made:
            L.post(t.at,[('a','pool' if mode=='pool' else 'b',CASH,1)])
            units+=3
        used.append(s.place)
    rest(w,'a',128)
    refusal=w.act('b',route('reply',('decline',)))
    v=scene('do',('A','B','C'))
    after=w.act('a',w.see(v,(refusal.at,)))
    pair(w,'a','b','do',11)
    fresh=w.act('a',scene('do',('D','E','F')))
    return dict(units=units,expense=9-L.balances['a',CASH],roles=used,after=after.words,
                renewed=fresh.words,seal=attest(w))


def life(ample,joined,relief,wear=0,gate=False,minutes=60):
    w=Room(origins={'n':Bounds(floors=(('k',3),))})
    for i in range(2):
        hands=w.act('m',route('h',('carry',),ticks=60,held=60-minutes))
        v=scene('h',local=('k',))
        n=4 if ample and hands.made else 0
        w.act('n',v,changes=(('k',n*i,n*(i+1)),))
    train(w,'n','solo',key='s',ticks=2,rest=1)
    for i in range(2):
        pair(w,'n','other','joint',i,mask=not joined,key='k')
    if gate:
        w.act('n',route('joint',('x','y','z'),cues=('rank',)),strain=(0,3,3))
    before=w.level['n','k']
    w.act('n',scene('h',local=('k',),silent=wear),
          changes=(('k',before,before+relief),))
    joint=scene('joint',('j','u','r'),('rank',),ticks=6,rest=2)
    solo=scene('solo',('s',),ticks=6,rest=2)
    s=w.act('n',scene('either',sites=(solo,joint),ticks=6))
    r=receipt(w,s)
    return dict(early=before,place=s.place,work=s.words,eligible=[b.opening.rule.place for b in r.motion.bids],
                blocked=r.motion.blocked,seal=attest(w))


def withheld(locked,minutes,abundant):
    w=Room()
    train(w,'m','offer')
    w.act('n',route('h',('call',)))
    if locked:
        w.act('m',route('offer',('risk',),cues=('rank',)),strain=(0,4,4))
    if abundant:
        train(w,'m','desk',cues=('known',))
    v=scene('offer',('help',),('rank',),ticks=60,held=60-minutes)
    if abundant:
        v=scene('either',sites=(v,scene('desk',('file',),('known',),ticks=60)),ticks=60)
    a=w.act('m',v)
    r=receipt(w,a)
    return [a.words,r.motion.blocked,len(r.motion.bids),r.view.free,attest(w)]


def synchrony(sync,loss):
    w=Room()
    train(w,'a','p')
    w.act('a',route('p',('signal',),cues=('x',)),strain=(0,loss,loss))
    for i in range(6):
        w.act('a',scene('p',('act',),('x',)))
    peer=w.act('b',route('drum',('tap',),intervals=(1,4,1)))
    v=route('drum',('tap',),intervals=(1,4,1) if sync else (4,1,4),
            sync=(1,4,1),ticks=3,rest=1)
    s=w.act('a',w.see(v,(peer.at,)))
    b=receipt(w,s).bounds
    return [b.tail,b.rise,b.used,b.rest,attest(w)]


def cost(domain,pole,early):
    w=Room()
    L=Ledger([('fund',CASH,5)])
    w.act('giver',route('h',('food',)),allowed=early)
    w.act('a',scene('h',local=('k',)),changes=(('k',0,int(early)),))
    train(w,'a',domain)
    train(w,'a','outside')
    starts=[]
    for i in range(3):
        available=L.balances['fund',CASH]>0
        peer=w.act('b',route('door',('no' if pole==4 else 'yes',)),allowed=available)
        v=scene(domain,(f'x{i}',),ticks=2,rest=1,handles=() if not available else None)
        if pole in (1,2):
            v=w.see(v,(peer.at,)) if peer.words else v
        a=w.act('a',v)
        if a.made:
            L.post(a.at,[('fund','a' if pole in (3,4) else 'b',CASH,2 if pole>=3 else 1)]
                   if L.balances['fund',CASH]>=2 or pole<3 else [('fund','a',CASH,1)])
        starts.append(a.made)
    challenge=w.act('b',route('door',('ask',)))
    if pole in (1,2):
        w.act('a',w.see(route(domain,('correction',),cues=('dispute',)),(challenge.at,)),
              strain=(0,2,2) if pole==2 else (0,0,0))
    free=scene(domain,('try',),('dispute',))
    out=scene('outside',('rest',))
    choice=w.act('a',scene('open',sites=(free,out)))
    return dict(choice=choice.words,initial=starts,remaining=L.balances['fund',CASH],
                positions=[s[2] for s in L.journal],seal=attest(w))


def arenas():
    w=Room()
    observed={}
    for name,i in zip(('probate','band','home','restaurant'),(1,0,1,0)):
        train(w,'p',name,slot=i,items=2)
        q=w.act('q',route('h',('query',)))
        s=w.act('p',w.see(scene(name,('x','y')),(q.at,)))
        observed[name]=[s.words,receipt(w,s).motion.parents]
    check(not w.act('p',scene('else',('x','y'))).words,'global read')
    return observed


def career(accept,alternate):
    w=Room()
    w.act('m',route('h',('touch',)))
    w.act('p',scene('h',('warm',)))
    train(w,'p','office')
    train(w,'p','studio')
    train(w,'p','speech')
    if not accept:
        w.act('p',route('office',('cost',),cues=('fee',)),strain=(0,3,3))
    a=w.act('p',scene('office',('contract',),('fee',)))
    b=w.act('p',scene('studio',('piece',),handles=None if alternate and not a.made else ()))
    say=w.act('p',scene('speech',('critique',)))
    return [a.words,b.words,say.words,w.clock,attest(w)]


def run():
    d={}
    under,withheld_help,compete=[withheld(*a) for a in ((False,0,False),(True,60,False),(False,60,True))]
    check(not under[0] and not under[1] and not under[3] and withheld_help[1]
          and withheld_help[3]>0 and compete[0]==('file',),'three absences')
    grid=[life(*x) for x in product((False,True),(False,True),(0,4))]
    check(grid[0]['place']=='solo' and grid[2]['place']=='joint' and
          grid[4]['place']=='solo','starvation rivals')
    people=[cost(p,k,a) for p,k,a in product(('care','craft','audit','speculation','command'),
                                               range(5),(False,True))]
    paired=[synchrony(x,n) for n in (0,4) for x in (False,True)]
    check(paired[2][1]>paired[3][1] and paired[2][2:4]==paired[3][2:4],'matched exposure')
    d['C25']=dict(lives=grid,limits=[under,withheld_help,compete],costs=people,intervals=paired,
                  blocked=life(False,True,0,gate=True),exhausted=life(False,True,0,wear=3080))
    a,b,c=[career(*x) for x in ((True,False),(False,True),(False,False))]
    check(a[0] and b[1] and not c[0] and not c[1],'careers')
    d['AC-A']=[a,b,c]
    d['AC-B']=arenas()
    check(len({v[0] for v in d['AC-B'].values()})==2,'arena')
    d['AC-C']=[feast(True),feast(False),feast(False,True)]
    check([len(x['actual']) for x in d['AC-C']]==[2,1,2],'external subsidy')
    check(b[2]==a[2]==c[2] and b[1]!=c[1],'alternative access')
    d['AC-D']=[b,c]
    a,b=d['AC-E']=[dormant(True,365),dormant(False,365)]
    check(a['words'] and not b['words'],'dormancy')
    d['AC-F']=grid[:4]+[life(False,True,0,wear=3080)]
    check(d['AC-F'][-1]['place']=='solo','overload')
    return d


def plane4():
    arms=[substitution(x) for x in ('replace','reciprocal','pool')]
    check(all(x['units']==27 and x['expense']==9 and x['renewed'] for x in arms)
          and not arms[0]['after'] and arms[1]['after']==arms[2]['after'] and arms[1]['after'],'withdrawal')
    return arms


if __name__=='__main__':
    print(digest(run()),digest(plane4()))
