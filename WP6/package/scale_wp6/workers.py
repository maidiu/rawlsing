"""Worker messages contain one local replay and a frozen public claim only."""
from dataclasses import replace
from astra_wp4 import Chronicle,Result,digest
from dunya_wp4.world import route
from dunya_wp4.writer import Writer,Claim,Fact,Offer
from dunya_wp4.ledger import require

NAMES=('z','m','q','a')


def opening(path):
    return Writer(path,(('pantry','UNIT',1),),[Fact('pantry',1,NAMES,renew=NAMES)],
                  Offer('desk','room',0,90,'owner','carry'),scope=('U-X','room'))


def proposals(shift=0):
    # Priorities come from physical rotation. Stable names are used only to serialize.
    return [Claim(name,'room'+str(i%2),'pantry',(i-shift)%len(NAMES),10,20,
            route('room'+str(i%2),('walk',)),(('pantry',name,'UNIT',1),),
            tender=((name,'pantry','LOCAL_CURRENCY_MINOR',1),),recognizes=False,
            continuation='refill',observed_version=1) for i,name in enumerate(NAMES)]


def prepare(packet):
    cut,c,local=packet
    book=Chronicle()
    for v,y in local:
        book.commit(c.actor,v,y)
    ask=book.ask(c.actor,c.face)
    return cut,c,ask.words,ask.motion.effort


def decide(path,packets,hook=None):
    w=opening(path)
    try:
        claims=tuple(p[1] for p in packets)
        require(len({p[1].actor for p in packets})==len(NAMES)==len(packets),'workers')
        require(all(p[0]==0 and p[2] and p[3]>0 for p in packets),'stale request')
        result=w.commit('ration',10,claims,expected=0,hook=hook)
        # Reconcile the canonical settlement with the precommit attempts.
        efforts={p[1].actor:p[3] for p in packets}
        for s in result['settled']:
            require(efforts[s['who']]==s['effort'],'lost exertion')
        before=w.head
        w.reopen()
        require(before==w.head,'restart')
        q=w.db.execute
        keys={str(k):[(bytes(a).hex(),bytes(b).hex()) for a,b in
                      q('select k,payload from keys where kind=? order by k',(k,))] for k in range(1,7)}
        require(all(keys.values()),'key coverage')
        blocked=sum(not s['physical'] for s in result['settled'])
        require(blocked==len(NAMES)-1 and sum(s['pending'] for s in result['settled'])==1
                and w.ledger.balances['pantry','UNIT']==0,'last unit')
        return dict(world=w.head,keys=keys,projection=result,
                    ledger=sorted((k,v) for k,v in w.ledger.balances.items()),
                    K5=digest(w.room.book.stream),discarded=blocked)
    finally:
        w.close()


def effective(transactions):
    free=2
    events=[]
    for minute,kind,n in sorted(transactions):
        settled=min(n,free)
        free-=settled
        events.append((minute,kind,settled))
    return events
