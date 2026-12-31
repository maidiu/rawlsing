from .fixtures import *
from pathlib import Path
from tempfile import TemporaryDirectory
from dunya_wp4.ledger import Debt, Quantity, Stock
from dunya_wp4.writer import Claim, Fact, Offer, Writer
from dunya_wp4.metabolism import Arena
from itertools import product


def tie(width,low,hazard=False):
    w=Room(origins={'p':Bounds(initial=48,floors=(('k',1),))})
    for i in range(2):
        for j in range(2):
            w.act('p',route('h',(f'a{i}',f'b{i}'),j,cues=('safe',)),key='k',
                  strain=(2,3,1) if hazard and j else ())
    w.act('q',route('street',('offer',)))
    w.act('p',scene('r',silent=3008 if width==1 else 0,local=('k',)),
          changes=(('k',0,int(not low)),))
    v=scene('h',('loaf1','loaf2'),x=(2,1),y=(0,0))
    a=w.act('p',v)
    b=w.act('p',v)
    r,s=receipt(w,a),receipt(w,b)
    check(not a.words and len(r.motion.contenders)>1,'first response')
    if b.words:
        check(r.ref in s.motion.parents,'missing hesitation')
    return [a.words,b.words,r.ref,s.motion.parents,attest(w)]


def _narrow():
    w=Room(origins={'p':Bounds(initial=48)})
    for i in range(2):
        refs=[]
        words=(f'a{i}',f'b{i}')
        for j,word in enumerate(words):
            s=w.act('p',route(str(j),(word,)))
            refs.append(receipt(w,s).ref)
        v=scene('whole',words,access=tuple(refs))
        proposal=packet(w,'p',v,*[(i,0,1) for i in refs])
        s=w.act('p',v,proposal=proposal)
        check(s.words==words and receipt(w,s).bounds.burst>0,'composition')
    w.act('b',route('post',('cue',)))
    w.act('p',scene('r',silent=3008))
    check(w.book.germ('p').bounds.width==1,'width before return')
    return w


def sequential():
    v=scene('whole',('x','y'))
    def step(w,offered,expected):
        s=w.act('p',offered)
        r=receipt(w,s)
        check(s.words==expected and len(s.words)<=1 and r.bounds.width==1,'one step')
        check(r.motion.effort==len(expected),'one charge')
        return s.words

    w=_narrow()
    a=step(w,v,('x',))
    b=step(w,v,('y',))
    baseline=[a,b,attest(w)]

    w=_narrow()
    x=step(w,v,('x',))
    peer=w.act('b',route('post',('again',)))
    quiet=step(w,w.see(scene('post',budget=0),(peer.at,)),())
    y=step(w,replace(v,handles=('y',)),('y',))
    interleaved=[x,quiet,y,attest(w)]

    w=_narrow()
    first=step(w,replace(v,handles=('y',)),('y',))
    external=[first,attest(w)]

    w=_narrow()
    step(w,v,('x',))
    # Keep both handles available so skipping the prefix cannot hide a reset.
    peer=w.act('b',route('post',('again',)))
    step(w,w.see(scene('post',budget=0),(peer.at,)),())
    revised=step(w,replace(v,matter=('spent','y')),('y',))
    return dict(baseline=baseline,interleaved=interleaved,external=external,
                changed_prefix=[revised,attest(w)])


def blackout(minutes,drain=24):
    spent=0
    w=Room(origins={'a':Bounds(initial=48,floors=(('k',1500),))})
    for name,key in (('one','k'),('two','z')):
        if minutes or name=='one':
            train(w,'a',name,key=key,ticks=2,rest=1)
    while spent<minutes:
        n=min(48,minutes-spent)
        s=w.act('a',scene('two',(f'f{spent}',),load=n,ticks=2*n,rest=n),key='z')
        check(s.effort==n,'effort budget')
        spent+=n
    w.act('b',route('hall',('ration',)))
    w.act('a',scene('r',local=('k',)),changes=(('k',0,1500),))
    acts=[]
    for j in range(60):
        w.act('a',scene('r',local=('k',),silent=1),changes=(('k',1500-j*drain,1500-(j+1)*drain),),
              strain=(21,21,21))
        u=scene('one',(f'take{j}',),ticks=2,rest=1)
        v=scene('two',(f'give{j}',),ticks=2,rest=1)
        s=w.act('a',scene('fork',sites=(u,v),ticks=2),key=None,
                changes=(('q',0,1),))
        r=receipt(w,s)
        acts.append((s.place,r.bounds.width,r.bounds.tail,len(r.bounds.pending),s.effort))
    first=next((i+1 for i,x in enumerate(acts) if x[0]=='one'),None)
    dark=[i+1 for i,x in enumerate(acts) if x[1]==1]
    return dict(prior=spent,first=first,dark=dark,days=acts,seal=attest(w))


def niche(switch,depth,pace):
    w=Room(origins={'a':Bounds(kinetics=(switch,1,depth,3),initial=48)})
    w.act('b',route('bench',('cue',)))
    for i in range(24):
        p=str(i%2) if pace else '0'
        w.act('a',route(p,(str(i),),ticks=2,rest=1))
    b=w.book.germ('a').bounds
    return dict(width=b.width,wear=b.wear,wake=b.wake,seal=attest(w))


def refinement(stimulus,toxin=0):
    w=Room()
    train(w,'n','x')
    w.act('m',route('gate',('ping',)))
    for _ in range(12):
        w.act('n',scene('x',('test',),intervals=(1,2,1) if stimulus else (),
                        silent=toxin,ticks=4,rest=1))
    b=w.book.germ('n').bounds
    s=w.act('n',scene('x',('ok',),intervals=(1,2,1)))
    rest(w,'n',32)
    return [b.scale,b.ceiling,b.rise,s.words,w.book.germ('n').bounds.scale,attest(w)]


def wood(enclosed, *, enforced_until=5):
    cash='LOCAL_CURRENCY_MINOR'
    opening=(('collector',cash,2),('shift',cash,1))
    forest=Fact('trees',1,('collector',),cue='maker')
    if enclosed:
        forest=replace(forest,cue='fence',enforced_until=enforced_until,
                       fine_legs=(('collector','owner',cash,1),),sanction_strain=(0,4,4))
    facts=(forest,Fact('practice',1,('collector',)),Fact('notice',1,('owner',)),
           Fact('shift',1,('collector',)))
    offer=Offer('fixture','forest',0,10,'owner','gather')
    stock=Stock(8,8,1)
    debt=Debt(0,4,Quantity(cash,1),2500)
    with TemporaryDirectory() as td:
        path=Path(td)/'forest.sqlite'
        w=Writer(path,opening,facts,offer,stocks={'trees':stock},debts={'collector':debt})
        def turn(at,item,face,actor='collector',legs=()):
            c=Claim(actor,item,item,0,at,at+1,face,legs)
            return w.commit('turn'+str(at),at,(c,))

        turn(0,'notice',route('gate',('post',)),'owner')
        for at in (1,2):
            turn(at,'practice',route('trees',('wood'+str(at),)))
        v=scene('trees',('fallen',))
        first=turn(3,'trees',v)
        a=w.room.public[-1]
        r=receipt(w.room,a)
        check(first['stocks']['trees']['remaining']==7 and stock.remaining==8
              and first['shortfalls']['collector']==0 and a.made,'first gathering')
        prior=w.head
        w.close()
        # Reconstruct the trained gate and resource clocks from the durable origin.
        w=Writer(path,opening,facts,offer)
        check(w.head==prior and w.stocks['trees']==Stock(8,7,1,3),'stock restore')
        later=turn(4,'trees',v)
        b=w.room.public[-1]
        gap=later['shortfalls']['collector']
        blocked=receipt(w.room,b).motion.blocked
        if gap and not b.made:
            turn(5,'shift',route('shift',('work',)),legs=(('shift','collector',cash,1),))
        def snapshot():
            return digest((w.head,w.ledger.journal,w.stocks,w.shortfalls,w.room.book.stream))
        seal=snapshot()
        w.reopen()
        check(snapshot()==seal and w.shortfalls['collector']==(gap if b.made else 0),
              'settlement replay')
        check(turn(3,'trees',v)==first and snapshot()==seal,'duplicate collection')
        check(not w.room.book.fallbacks,'wood index')
        result=dict(stock=first['stocks']['trees']['remaining'],initial=a.words,repeat=b.words,
                    lineage=r.view.milieu,penalty=[leg for leg in w.ledger.journal if leg[2]=='owner'],
                    last=w.room.public[-1].place,seal=seal,first_strain=r.result.strain,
                    repeat_cues=receipt(w.room,b).view.milieu,blocked=blocked,shortfall=gap,
                    after_repeat=later['stocks']['trees'],after_shift=w.shortfalls['collector'],
                    draws=[ans['settled'][0]['draw'] for ans in (first,later)])
        w.close()
        return result


def depth(full,occlude):
    w=Room()
    train(w,'p','source')
    for i in range(3):
        a=w.act('p',scene('source',(str(i),)))
        b=w.act('q',w.see(route('answer',('echo',)),(a.at,)))
        v=scene('source',(f'x{i}',))
        if full:
            v=w.see(v,(b.at,),(a.at,))
        w.act('p',v,strain=(2,2,0))
    train(w,'p','shift')
    w.act('p',route('shift',('s',),cues=('veto',)),strain=(0,3,3))
    x=w.act('p',scene('shift',('r',),('veto',)))
    r=receipt(w,x)
    ref=1
    u=scene('desk',('source.0.0',),('veto',) if occlude else (),access=(ref,))
    if occlude:
        w.act('p',route('source',('scar',),cues=('veto',)),strain=(0,4,4))
    bank=w.book.interpret('p',u)
    if bank['sources']:
        s=w.act('p',u,proposal=packet(w,'p',u,(ref,0,1)))
    else:
        s=w.act('p',scene('desk',('source.0.0',)))
    return dict(benchmark=r.bounds.benchmark,discrepancy=r.motion.discrepancy,
                retained=bank['sources'],response=s.words,seal=attest(w))


def vectors():
    metrics=[]
    for values in ((2,2,1,1,0),(1,2,1,1,3),(2,0,2,1,1),(2,1,1,2,0),(0,0,1,2,0),
                   (0,2,0,3,1),(1,1,1,1,1),(2,0,1,1,3),(1,2,0,1,2)):
        arena=Arena(*values)
        w=Room()
        for i in range(8):
            w.act('p',route('hall',(str(i),)))
            arena.offer(w,'q',i,'p',i%3)
        rows=[e.receipt for e in w.book.stream if e.receipt.view.who=='q']
        metrics.append([values,[sum(len(r.view.seen) for r in rows),
            sum(int(r.view.matter[0]!=r.view.milieu[0]) for r in rows),
            sum(r.result.strain[1] for r in rows),sum(r.bounds.wake for r in rows)]])
    check(len({tuple(y) for _,y in metrics})>=4,'collapsed vectors')
    return metrics


def run():
    o={}
    t=[tie(1,True),tie(2,False),tie(1,False),tie(1,True,True)]
    check([len(x[1]) for x in t]==[1,2,0,0],'tie ladder')
    step=sequential()
    days=[blackout(n) for n in (0,320,1450)]
    check([x['first'] for x in days]==[1,14,None] and
          all(x['dark']==list(range(36,61)) for x in days),'duration')
    sensitivity=[blackout(320,n)['first'] for n in (20,28)]
    check(sensitivity[0]>days[1]['first']>sensitivity[1] and
          not any(x[3] for x in days[0]['days']) and
          all(x[0]=='two' and x[4]==1 for x in days[2]['days']),'margin')
    o['ADV-TIP-BLACKOUT']=dict(ties=t,steps=step,days=days,drain20_28=sensitivity)
    a,b,c,d=[niche(k,n,j) for k,n in ((8,48),(1,16)) for j in (False,True)]
    check(a['width']>c['width'] and b['wear']>d['wear'] and b['width']<d['width'],'pacing')
    u,v,z=refinement(False),refinement(True),refinement(True,16)
    check(u[0]>v[0] and v[4]>v[0] and z[1]<v[1] and not z[2] and z[3]==v[3],'silent debit')
    o['ADV-CHAPMAN']=dict(niches=[a,b,c,d],resolution=[u,v,z])
    a,b,c=[depth(*x) for x in ((False,False),(True,False),(True,True))]
    check(a['discrepancy']<b['discrepancy'] and b['response'] and not c['response'],'benchmark')
    joint,closed,narrow=[repair(*x) for x in ((False,True),(True,True),(False,False))]
    check(joint['words']==('restore',) and closed['words']==('erase',) and joint['packet']
          and not closed['packet'] and not narrow['gap'] and joint['gap']>0,'breach')
    o['ADV-LORDE']=dict(depth=[a,b,c],breach=[joint,closed,narrow])
    a,b=wood(False),wood(True)
    expired=wood(True,enforced_until=4)
    check(a['stock']==b['stock']==expired['stock']==7 and
          a['initial']==b['initial']==expired['initial']==('fallen',),'matched ecology')
    check(a['draws']==[1,1] and not a['penalty'] and not a['first_strain']
          and a['repeat'] and not a['shortfall'] and a['lineage']==('maker',),'commons')
    check(b['draws']==[1,0] and b['blocked'] and not b['repeat'] and b['last']=='shift'
          and b['shortfall']==1 and b['after_shift']==0 and len(b['penalty'])==1
          and b['first_strain']==(0,4,4) and b['lineage']==('fence',),'enforcement')
    check(expired['penalty']==b['penalty'] and expired['first_strain']==b['first_strain']
          and not expired['repeat_cues'] and expired['repeat']==a['repeat']
          and not expired['blocked'] and expired['draws']==a['draws']
          and expired['shortfall']==1 and expired['last']=='trees','enforcement expiry')
    check([x['after_repeat']['remaining'] for x in (a,b,expired)]==[7,8,7],'regeneration')
    o['ADV-WOOD-THEFT']=[a,b,expired]
    return o


def repair(restrict,cofire):
    """Equal material breach. Prior contact varies whether a repair competes."""
    w=Room()
    train(w,'p','tools',key='restore')
    train(w,'p','remove',key='cut')
    for i in range(4):
        a=w.act('p',scene('tools',(str(i),)),key='restore')
        b=w.act('q',w.see(route('other',('echo',)),(a.at,)))
        v=scene('tools',('span'+str(i),))
        if cofire:
            v=w.see(v,(b.at,),(a.at,))
        w.act('p',v,key='restore')
    # Loss threatens an established arrangement. Only one history has a costly gate on repair.
    if restrict:
        w.act('p',route('tools',('prior',),cues=('breach',)),strain=(0,3,3),key='restore')
    train(w,'p','shift')
    w.act('p',route('shift',('scar',),cues=('breach',)),strain=(0,3,3))
    q=w.act('q',route('other',('loss',),local=('k',)),key='k',gain=-1)
    seen=w.see(scene('shift',('ask',),('breach',)),(q.at,))
    trace=receipt(w,w.act('p',seen))
    v=w.see(scene('desk',('tools.0.0',),('breach',),access=(1,)),(q.at,))
    offered=w.book.interpret('p',v)['sources']
    # Both alternatives retain the actual public edge. A gated route cannot enter the packet.
    x=w.see(scene('tools',('restore',),('breach',)),(q.at,))
    y=w.see(scene('remove',('erase',),('breach',)),(q.at,))
    s=w.act('p',scene('cut',sites=(x,y)))
    return dict(heard=trace.view.seen,gap=trace.motion.discrepancy,packet=offered,words=s.words,
                via=receipt(w,s).motion.parents,seal=attest(w))


if __name__=='__main__':
    print(digest(run()),digest(vectors()))
