"""Paired interventions on reachable materials, schedules, and other people's work."""
from .fixtures import *
from .contingency_wp4 import access
from dunya_wp4.ledger import Ledger
from dunya_wp4.metabolism import Calendar
from itertools import product

CASH='LOCAL_CURRENCY_MINOR'


def depletion(sleep):
    w=Room()
    for i in range(2):
        pair(w,'n','m','learn',i)
    train(w,'m','lift',items=1,load=3)
    for i in range(8):
        w.act('m',route('shift',(f'task{i}',),ticks=120,held=89,rest=30 if sleep else 0),
              strain=(0,0,0) if sleep else (0,4,4))
        w.act('n',scene('home',local=('k',)),changes=(('k',i,i+1),))
    child=w.act('n',scene('learn',('a','b','c')))
    before=w.act('m',scene('lift',('x',),load=3))
    rest(w,'m',4096)
    after=w.act('m',scene('lift',('y',),load=3))
    return dict(n=child.words,prior=before.made,recovered=after.made,
                ceiling=receipt(w,before).bounds.ceiling,seal=attest(w))


def limit(provision,slot):
    w=Room()
    for i in range(2):
        w.act('m',route('h',('supply',)))
        w.act('n',scene('h',local=('k',)),changes=(('k',i*provision,(i+1)*provision),))
        msg=w.act('m',route('door',('stop',)))
        v=w.see(route('reply',('continue'+str(i),'yield'+str(i)),slot),(msg.at,))
        w.act('n',v)
    msg=w.act('m',route('door',('stop',)))
    answer=w.act('n',w.see(scene('reply',('continue','yield')),(msg.at,)))
    return answer.words


def burden(lost,penalty=0):
    w=Room()
    L=Ledger([('m.free','CARE_MIN',60),('b.free','CARE_MIN',60),('m',CASH,2)])
    src='b' if lost else 'm'
    s=w.act(src,route('rota',('release',),ticks=30,held=29))
    if s.made:
        L.post(s.at,[(src+'.free',src+'.used','CARE_MIN',30)])
    w.act('m',route('h',('carry',),ticks=30,held=29))
    n=w.act('n',scene('h',('touch',),local=('q',)),changes=(('q',0,1),))
    return dict(local=digest(receipt(w,n)),legs=L.journal,effort=w.public[1].effort,
                exit=L.balances['m',CASH]>=penalty)


def reserve(funded,key,roster):
    w=Room()
    L=Ledger([('fund','UNIT',funded)])
    a=w.act('p',route('site',('ask',),ticks=60,held=59),strain=(0,3,3))
    u=w.see(route('site',('help',),handles=None if key else ()),(a.at,))
    b=w.act('q',u,allowed=bool(roster and L.balances['fund','UNIT']))
    if b.made:
        L.post(b.at,[('fund','served','UNIT',1)])
    c=w.act('p',w.see(scene('home',('warm',)),(b.at,)) if b.made else scene('home'))
    calendar=Calendar({'p':120})
    check(calendar.book('p',0,90,'shift',1),'shift')
    supplied=30*L.balances['served','UNIT']
    own=min(60-supplied,30)
    check(calendar.book('p',90,90+own,'home',0),'home')
    service=w.act('p',route('home',('provide',),ticks=own,held=own-1))
    actual=supplied+(own if service.made else 0)
    sound=w.act('q',route('post',('notice',)))
    return dict(shortfall=60-actual,schedule=calendar.slots,used=L.balances['served','UNIT'],reply=b.words,
                times=[x.at for x in (a,b,c,sound)],visible=receipt(w,c).view.beside,
                cost=a.effort,seal=attest(w))


def redirect(has_alt,shared,blocked=True):
    w=Room()
    train(w,'a','start',key='k')
    if has_alt:
        train(w,'a','other',key='k' if shared else 'j')
        train(w,'a','next',key='j' if shared else 'r')
    s=w.act('b',route('door',('shut',)))
    w.act('a',w.see(route('start',('old',),cues=('lock',)),(s.at,)),key='k',strain=(0,3,3))
    u=scene('start',('x',),('lock',) if blocked else ())
    first=w.act('a',u,key='k')
    later=w.act('a',scene('other',('shift',)),key='k' if shared else 'j')
    return dict(prior=first.words,later=later.words,blocked=receipt(w,first).motion.blocked,
                pressure=sum(t.pressure for t in receipt(w,later).motion.traces),
                channels=[t.evidence[0][0] for t in receipt(w,later).motion.traces],
                seal=attest(w))


def dormant(acquire,delay=128):
    w=Room(limit=2)
    if acquire:
        train(w,'a','entry')
    for i in range(delay):
        w.act('a',scene('room'+str(i),('still',),ticks=2,rest=1))
    peer=w.act('b',route('hall',('ping',)))
    s=w.act('a',w.see(scene('entry',('old',)),(peer.at,)))
    return dict(words=s.words,access=receipt(w,s).view.access,history=attest(w),
                drops=w.book.germ('a').index.drops)


def expression(force=False,restrict=False):
    w=Room()
    train(w,'a','line',cues=('watch',) if force else ('invite',))
    guard=w.act('b',route('hall',('watch',)))
    if force:
        w.act('a',route('line',('warn',),cues=('alone',)),strain=(0,3,3))
    same=w.act('a',w.see(scene('line',('yes',),('watch',)),(guard.at,)))
    later=w.act('a',scene('line',('try',),('alone',),handles=() if restrict else None))
    back=w.act('a',scene('line',('try',)))
    return dict(same=same.words,route=receipt(w,same).motion.parents,
                later=later.words,back=back.words,seal=attest(w))


def flash(mask=False,reverse=False,missing=False):
    w=Room()
    completed=[]
    for i in range(2):
        if missing:
            w.act('a',scene('p'))
            w.act('b',route('p',('alone',)))
        else:
            a,b,c=pair(w,'a','b','p',i,mask=mask,reverse=reverse)
            completed.append(c.made)
    s=w.act('a',scene('p',('x','y','z')))
    return dict(solo=s.words,joint=completed,parents=receipt(w,s).motion.parents,seal=attest(w))


def feast(external,substitute=False):
    w=Room()
    people=['a','b']+(['c'] if substitute else [])
    available={'a':30,'b':30 if external else 0,'c':30}
    feasible=[]
    for n in (1,2):
        for plan in product(people,repeat=n):
            cal=Calendar(available)
            if all(cal.book(who,30*i,30*(i+1),'service',0) for i,who in enumerate(plan)):
                feasible.append(plan)
    best=max(feasible,key=len)
    for a in people:
        if a in best:
            w.act(a,route('h',('lift',),ticks=30,held=29))
        else:
            rest(w,a,30)
    return dict(feasible=feasible,actual=best,recovery=receipt(w,w.public[1]).bounds.rest,
                seal=attest(w))


def finite(original,other,exclusive):
    w=Room()
    train(w,'a','song')
    w.act('b',route('h',('voice',)))
    s=w.act('a',scene('song',('voice',),handles=None if original else ()))
    alt=w.act('a',scene('song',('other',),handles=None if other and not exclusive else ()))
    return s.words,alt.words


def transfer(pattern,held=True):
    w=Room()
    for i in range(2):
        pair(w,'a','b','old',i,items=(str(i),'tool',str(i)))
    if held:
        w.act('a',scene('old',('c','d','c')))
    s=w.act('a',scene('new',pattern))
    return dict(words=s.words,proof=[o.proved for o in receipt(w,s).motion.openings],
                seal=attest(w))


def chain(divert):
    L=Ledger([('clinic',CASH,100)])
    w=Room()
    bill=w.act('owner',route('clinic',('bill',)))
    if divert and bill.made:
        L.post(bill.at,[('clinic','creditor',CASH,20)])
    cal=Calendar({'p':30})
    fee=90
    funded=L.can([('clinic','p',CASH,fee)])
    s=w.act('p',route('clinic',('service',),ticks=30,held=29),allowed=funded)
    if s.made:
        L.post(s.at,[('clinic','p',CASH,fee)])
        check(cal.book('p',0,30,'clinic',fee) and not cal.book('p',0,30,'outside',fee),'alias')
    return dict(journal=L.journal,served=30*int(s.made),attempt=s.effort)


def recognition(accept):
    w=Room()
    L=Ledger([('office',CASH,5)])
    train(w,'m','loom')
    item=w.act('m',scene('loom',('hem',)))
    decision=w.act('o',w.see(route('desk',('stamp',),handles=None if accept else ()),(item.at,)))
    if decision.made:
        L.post(decision.at,[('office','m',CASH,5)])
    later=w.act('m',scene('loom',('new',)))
    return dict(item=item.words,pay=L.balances['m',CASH],later=later.words,
                fatigue=receipt(w,item).bounds.wake,seal=attest(w))


def successor(transfer,renew):
    w=Room()
    L=Ledger([('owner','UNIT',1),('fund',CASH,1)])
    s=w.act('owner',route('desk',('key',)))
    if s.made and transfer:
        L.post(s.at,[('owner','member','UNIT',1)])
    first=w.act('member',route('work',('serve',)))
    if first.made:
        L.post(first.at,[('fund','owner' if renew else 'member',CASH,1)])
    if renew and L.balances['owner',CASH]:
        L.post(3,[('owner','veto',CASH,1)])
    open_now=L.balances['member','UNIT']>0 and not L.balances['veto',CASH]
    second=w.act('member',route('work',('again',),handles=None if open_now else ()))
    return dict(initial=first.words,continued=second.words,legs=L.journal,seal=attest(w))


def run():
    d={}
    a,b=d['C01']=[depletion(x) for x in (True,False)]
    check(a['n']==b['n'] and a['n'] and a['prior'] and not b['prior'] and b['recovered'],'depletion')
    cells=[limit(n,k) for n,k in product((8,3),(0,1))]
    check(cells==[('continue',),('yield',)]*2,'limit')
    shifts=[access(mask,novel=slot) for mask,slot in product((False,True),(1,2))]
    check(shifts[0]['response']!=shifts[1]['response'] and not any(x['response'] for x in shifts[2:]),'novelty')
    d['C02']=dict(limit=cells,novelty=shifts)
    a,b=d['C03']=[burden(x) for x in (True,False)]
    check(a['local']==b['local'] and a['legs']!=b['legs'],'hidden cost')
    d['C04']=[reserve(0,False,False),reserve(1,True,True),reserve(1,False,True)]
    check([x['used'] for x in d['C04']]==[0,1,0] and d['C04'][1]['visible'] and [x['shortfall'] for x in d['C04']]==[30,0,30],'cover')
    a,b=d['C05']=[burden(False,n) for n in (0,3)]
    check(a['effort']==b['effort'] and a['exit']!=b['exit'],'exit')
    a,b,c=d['C06']=[redirect(True,True),redirect(False,False),redirect(True,False)]
    check(a['blocked'] and a['later'] and not b['later'] and c['channels']!=a['channels'] and a['pressure']>c['pressure'],'shift')
    a,b=d['C07']=[dormant(x) for x in (True,False)]
    check(a['drops'] and a['words'] and not a['access'] and not b['words'],'sediment')
    a,b=d['C08']=[expression(x) for x in (True,False)]
    check(a['same']==b['same'] and a['route']!=b['route'] and a['later']!=b['later'],'ancestry')
    a,b=d['C09']=[expression(False,x) for x in (True,False)]
    check(a['later']!=b['later'] and a['back']==b['back'],'permission')
    a,b=d['C10']=[flash(),flash(missing=True)]
    c,e=d['C11']=[flash(mask=True),flash(reverse=True)]
    check(a['solo'] and not any(x['solo'] for x in (b,c,e)),'joint')
    a,b,c=d['C12']=[feast(True),feast(False),feast(False,True)]
    check([len(x['actual']) for x in (a,b,c)]==[2,1,2] and b['recovery']==30,'schedule')
    d['C13']=[finite(*x) for x in ((1,1,1),(0,1,1),(0,1,0),(0,0,0))]
    check([tuple(map(bool,x)) for x in d['C13']]==[(1,0),(0,0),(0,1),(0,0)],'bearer')
    a,b,c=d['C14']=[transfer(('a','b','a')),transfer(('a','b','c')),transfer(('a','b','a'),False)]
    check(a['words'] and a['proof']==[()] and not b['words'] and not c['words'],'false bridge')
    a,b=d['C19']=[chain(x) for x in (True,False)]
    check(a['served']==0 and b['served']==30 and a['attempt']==b['attempt'],'claims')
    a,b=d['C20']=[recognition(x) for x in (False,True)]
    check(a['item']==b['item'] and a['later']==b['later'] and a['fatigue']==b['fatigue']
          and a['pay']==0<b['pay'],'rejection')
    a,b=d['C21']=[successor(x,False) for x in (True,False)]
    check(a['continued'] and not b['continued'],'retained signature')
    a,b=d['C22']=[successor(True,x) for x in (True,False)]
    check(a['initial']==b['initial'] and not a['continued'] and b['continued'],'renewal')
    return d


if __name__=='__main__':
    print(digest(run()))
