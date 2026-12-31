"""Access and dated opportunity tests separate physical and institutional effects."""
from .fixtures import *
from .ledger_wp4 import CASH
from dunya_wp4.ledger import Ledger,Lot,Stock,Debt,Quantity
from dunya_wp4.writer import Writer,Offer,Fact,Claim
from dunya_wp4.metabolism import Access


def tender(recognize):
    w=Writer(':memory:',[('grain','KCAL',10),('p',CASH,4)],
        [Fact('grain',2,('p','q'))],Offer('local','shop',0,10,'site','service'))
    claims=(Claim('p','lot','grain',0,0,1,route('store',('collect',)),
           (('grain','n','KCAL',10),),tender=(('p','seller',CASH,4),),recognizes=recognize),
           Claim('q','lot','grain',1,0,1,route('hall',('collect',)),(('grain','q','KCAL',10),)))
    out=w.commit('sale',0,claims)
    w.reopen()
    balances=w.ledger.balances
    row=[balances['n','KCAL'],balances['seller',CASH],out['settled'][0]['pending'],w.head]
    w.close()
    return row


def bearer():
    w=Room()
    chain=Lot(0,'n','p','m','r','q','seed')
    L=Ledger([('r.free','CARE_MIN',30),('p',CASH,4),('q','KCAL',10)])
    first=w.act('q',route('desk',('open',)))
    second=w.act('r',w.see(route('site',('cover',),ticks=30,held=29),(first.at,)))
    if second.made:
        L.post(second.at,[('r.free','r.used','CARE_MIN',30)])
    third=w.act('m',w.see(route('site',('carry',)),(second.at,)))
    if third.made:
        L.post(third.at,[('q','n','KCAL',10)])
    fourth=w.act('p',route('store',('pay',)))
    if fourth.made:
        L.post(fourth.at,[('p','m',CASH,4)])
    child=w.act('n',scene('h',local=('k',)),changes=(('k',0,L.balances['n','KCAL']),))
    check(L.balances['r.free','CARE_MIN']==0 and child.changes==(('k',0,10),)
          and not receipt(w,child).view.seen,'hidden bearer')
    return dict(graph=chain.edges(),entries=L.journal,seal=attest(w))


def chalk(signal):
    w=Room()
    first=w.act('a',route('hall',('x',),track='first'))
    v=scene('hall',('x',),handles=())
    if signal:
        v=w.see(v,(first.at,))
    two=w.act('b',v)
    later=w.act('b',scene('hall',('new',)))
    return receipt(w,two).view.beside,later.words,attest(w)


def check_law():
    a,b=tender(True),tender(False)
    check(a[:3]==[10,4,False] and b[:3]==[10,0,True],'premise')
    x,y=chalk(True),chalk(False)
    check(x[0]!=y[0] and not x[1] and not y[1],'exposure alone')
    return dict(succession=succession(),scaffold=scaffold(),tender=[a,b],provenance=bearer(),projection=[x,y])


def succession():
    from dunya_wp4.continuity import Transfer,Custody
    w=Room()
    titles=Custody(w)
    a=w.act('a',route('desk',('key',)))
    titles.install('one',Transfer('a','b',a.at,'',1,10))
    b=w.act('b',route('hall',('pass',)))
    titles.install('two',Transfer('b','c',b.at,'one',2,9))
    prior=titles.holder('two',3)
    refuse(lambda:titles.revoke('one','b'))
    titles.revoke('one','a')
    lost=titles.holder('two',4)
    check(prior=='c' and lost is None,'dependency')
    return [prior,lost,attest(w)]


def scaffold():
    w=Room()
    for i in range(2):
        tags=(str(i),'tool',str(i))
        a=w.act('m',route('p',tags,0,track=str(i)))
        b=w.act('n',route('p',tags,1,0,track=str(i)),feeds=(a.at,))
    later=w.act('n',scene('p',('a','b','a')))
    check(later.words==('b',) and receipt(w,later).motion.alternatives[0].roles==(0,1),'unearned start')
    return later.words,attest(w)
