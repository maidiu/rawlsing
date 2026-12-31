"""Exercise actual process death at both SQLite boundaries."""
from dataclasses import replace
import json,os,sys,subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
from astra_wp4 import Chronicle,digest
from dunya_wp4.ledger import Ledger,Lot,Stock,Debt,Quantity,SORTS
from dunya_wp4.writer import Claim,Fact,Offer,Writer
from dunya_wp4.world import Room,scene,route
from dunya_wp4.metabolism import Access,Contact,Register,schedule
from .check import check,refuse,ROOT

CASH=SORTS[0]


def setup(path):
    facts=(Fact('pantry',1,('z','a'),renew=('z','a')),)
    return Writer(path,[('pantry','UNIT',1),('z',CASH,1)],facts,
                  Offer('fixture','here',0,99,'provider','test'))


def claims():
    return tuple(Claim(a,'loaf','pantry',rank,1,2,
        route(a,('walk',),ticks=1), (('pantry',a,'UNIT',1),),
        tender=((a,'pantry',CASH,1),), recognizes=False,continuation='slot')
        for rank,a in enumerate(('z','a')))


def crash(path,side):
    w=setup(path)
    def fault(point):
        if point==side:
            os._exit(71 if point=='before' else 72)
    w.commit('loaf',1,claims(),hook=fault)
    raise RuntimeError('missed hook')


def loaf():
    records=[]
    for side in ('continuous','before','after','reversed'):
        with TemporaryDirectory() as td:
            p=str(Path(td)/'trial.sqlite')
            if side in ('before','after'):
                proc=subprocess.run([sys.executable,'-B']+(['-O'] if not __debug__ else [])+
                    ['-m','proofs.ledger_wp4',p,side],cwd=ROOT,capture_output=True)
                check(proc.returncode==(71 if side=='before' else 72),proc.stderr[-500:])
            w=setup(p)
            check(w.cut==int(side=='after'),('durability',side))
            c=claims()
            ans=w.commit('loaf',1,c[::-1] if side=='reversed' else c)
            check(ans==w.commit('loaf',1,c),'duplicate')
            refuse(lambda:w.commit('loaf',1,c[:1]))
            refuse(lambda:w.commit('next',2,c,expected=0))
            w.close()
            w=setup(p)
            rows=ans['settled']
            check([x['physical'] for x in rows]==[True,False] and rows[0]['who']=='z'
                  and not rows[0]['accepted'] and sum(x['pending'] for x in rows)==1
                  and [s.effort for s in w.room.public]==[1,1] and
                  w.ledger.balances['pantry','UNIT']==0 and len(w.ledger.journal)==1,'loaf')
            records.append((w.head,digest(w.room.book.stream),ans))
            w.close()
    check(all(x==records[0] for x in records),'crash drift')
    return dict(history=records[0],runs=len(records),retry_conflicts=len(records))


def coupled():
    result=loaf()
    other=setup(':memory:')
    pair=tuple(replace(c,consent=('joint',)) for c in claims())
    denied=other.commit('withheld',1,pair)
    check(not other.ledger.journal and all(s['effort']==1 and not s['physical']
          for s in denied['settled']),'failed consent')
    other.close()
    swap=[]
    for reply,stock in ((True,1),(False,1),(True,0)):
        w=Writer(':memory:',[('a','UNIT',1),('b','KCAL',stock)],
            [Fact('a',1,('a',)),Fact('b',1,('b',))],Offer('trial','all',0,10,'s','test'))
        pair=tuple(Claim(a,'item',a,i,1,2,route(a,('exchange',)) if reply or not i else scene(a),
            ((a,b,'KCAL' if i else 'UNIT',1),),consent=(b,),exchange='market')
            for i,(a,b) in enumerate((('a','b'),('b','a'))))
        ans=w.commit('swap',1,pair)
        swap.append([len(w.ledger.journal),sum(x['effort'] for x in ans['settled'])])
        check((w.ledger.balances['a','KCAL'],w.ledger.balances['b','UNIT'])==
              ((1,1) if reply and stock else (0,0)),'partial exchange')
        w.close()
    check(swap==[[2,2],[0,1],[0,2]],'mutual consent')

    def memory(order):
        w=Room(limit=1)
        for word in order:
            w.act('a',route('post',(word,)))
        for i in range(128):
            w.act('a',scene(str(i),('x',)))
        w.act('b',route('post',('ask',)))
        def read(b):
            n=0
            for i in range(1,len(b.stream)+1):
                word=b.project(i)
                if word==('r',):
                    n+=1
                elif word==('n',):
                    n=0
            return n
        replay=Chronicle.replay(w.book.stream,indexed=False)
        check(read(w.book)==read(replay) and not w.book.fallbacks,'order lost')
        return read(replay)
    counts=[memory(x) for x in ('rnrr','nrrr')]
    check(counts==[2,3],'rollup')
    w=Room()
    cal=Register({'p':60})
    bank=Ledger([('employer',CASH,16)])
    for who in ('a','b'):
        s=w.act(who,route(who,('hire',)))
        if s.made and cal.reserve('p',0,60,who,8):
            live=w.act('p',route(who,('serve',),ticks=60,held=59))
            if live.made:
                bank.post(live.at,[('employer','p',CASH,8)])
    check(cal.reserve('p',120,180,'promise',0),'dated promise')
    for i in range(100):
        cal.leave('p')
        refuse(lambda:cal.leave('p'))
        cal.enter('p')
        refuse(lambda:cal.enter('p'))
        check(not cal.reserve('p',0,60,'b',8) and not cal.reserve('p',120,180,'c',8),'alias')
    check(len(bank.journal)==1 and bank.balances['p',CASH]==8 and
          cal.reserve('p',60,120,'b',8) and len(cal.moves)==200,'calendar')
    events=[(9,'a','spend',1),(10,'b','freeze',1),(11,'a','request',1)]
    timelines=[schedule(Room(),ev,2) for ev in (events,events[::-1],
                 [(12 if i==10 else i,a,b,n) for i,a,b,n in events])]
    check(timelines[0]==timelines[1] and timelines[0][:3]==(0,1,1)
          and timelines[2][:3]==(0,0,2),'effective times')
    return {'C-W1':dict(last=result,swap=swap,withheld=denied),'C-W3':counts,
            'C-W4':dict(resident=cal.active,paid=bank.journal,cycles=len(cal.moves)//2),'C-W5':timelines}


def conservation():
    L=Ledger([('a',k,20) for k in SORTS])
    for k in SORTS:
        L.post(1,[('a','a.used',k,7)])
    refuse(lambda:L.post(2,[('a','b',CASH,14)]))
    refuse(lambda:L.post(2,[('a','b','WEAR_MILLI',1)]))
    refuse(lambda:Quantity(CASH,1)+Quantity(SORTS[1],1))
    d=Debt(0,10,Quantity(CASH,100),100)
    gap=d.shortfall(10,Quantity(CASH,102))
    check(gap==8,'debt')
    lot=Lot(2,'child','sender','maker','neighbor','owner','lot0')
    sink=Stock(9,9,1)
    sink.take(0,9)
    refuse(lambda:sink.take(1,2))
    check(sink.take(2,2)==0 and len(lot.edges())==4,'sink or provenance')
    w=Room()
    c=Contact(w)
    c.aggregate(0,1,'m','n',1)
    check(not c.work,'invented contact')
    for a in ('m','m','k'):
        s=w.act(a,route('h',('feed',)))
        signal=c.provide(s,'n','h',(a,'n'),3,2)
        refuse(lambda:c.provide(s,'n','h',(a,'n'),3,2))
        w.act('n',scene('h',signal))
    check(c.possible('m','n',('n',),1) and not c.possible('k','n',('n',),1)
          and not c.possible('m','n',(),1),'unsupported practice')
    paths=c.available('n',('m','k'),9)
    c.responses.append((8,'m','n',False))
    check(paths==('k','m') and c.available('n',paths,9)==('k',),'plural contacts')
    bank=Ledger([('h',CASH,10),('m',CASH,4),('k',CASH,4),('m','KCAL',3)])
    g=Access(w,bank,'h')
    def act(a,word):
        return w.act(a,route('h',(word,)))
    refuse(lambda:g.install(act('m','install')))
    g.inspect(act('m','inspect'))
    g.install(act('m','install'))
    check(not g.open('k',g.enforced) and g.open('k',g.enforced+1) and g.title=='m','expiry')
    earlier=g.enforced
    g.maintain(act('m','maintain'))
    check(g.enforced==earlier+4,'renewal')
    g.contribute(act('m','contribute'))
    refuse(lambda:g.contribute(act('m','contribute')))
    g.offer(act('m','offer'),'k',30)
    refuse(lambda:g.accept(act('k','accept')))
    g.inspect(act('k','inspect'))
    g.accept(act('k','accept'))
    refuse(lambda:g.earn(act('m','work'),3))
    g.contract(act('m','sign'))
    g.earn(act('m','work'),3)
    g.pool(act('m','pool'),2)
    g.suspend(act('k','suspend'),'m',4,('m',))
    refuse(lambda:g.earn(act('m','work'),3))
    g.draw(act('m','draw'),2)
    g.withdraw(act('m','leave'))
    g.maintain(act('k','maintain'))
    eligible=('m','k')
    g.petition(act('m','petition'),eligible,2)
    refuse(lambda:g.petition(act('m','petition'),eligible,2))
    g.petition(act('k','petition'),eligible,2)
    check(g.title is None and bank.balances['commons','KCAL']==1 and
          not g.open('m',g.enforced) and g.open('m',g.enforced+1),'residual enforcement')
    check(not g.terms and bank.balances['pool',CASH]==0,'wages')
    return dict(totals=L.check(),debt_shortfall=gap,lot=lot.edges(),paths=paths,
                payments=bank.journal,authority=g.title,clock=w.clock)


def parity(out=None):
    hot=Room(limit=4)
    cold=Room(indexed=False)
    for i in range(5000):
        who='p'+str(i%50)
        k=i//50
        pos='s'+str(k%17)
        v=(route(pos,(str(i),)) if k<34 else scene(pos,(str(i),)))
        a=hot.act(who,v)
        b=cold.act(who,v)
        check(a==b and hot.book.stream[-1]==cold.book.stream[-1],('cold',i))
    check(not hot.book.fallbacks and len(hot.book.stream)==5000,'fallback')
    from astra_wp4.history import full
    for who in hot.clock:
        g=hot.book.germ(who)
        for k,refs in g.index.archive.items():
            check(tuple(refs)==full(g.history,k),('postings',who,k))
    import gzip,hashlib
    from astra_wp4 import encode
    raw=b''.join(encode(e)+b'\n' for e in hot.book.stream)
    packed=gzip.compress(raw,compresslevel=6,mtime=0)
    check(gzip.decompress(packed)==raw,'compressed replay')
    if out is not None:
        (out/'EVENTS_5000.jsonl.gz').write_bytes(packed)
    tail=hot.book.undo()
    refuse(lambda:hot.book.redo(replace(tail,receipt=replace(tail.receipt,issued=('forged',)))))
    hot.book.redo(tail)
    check(hot.book.stream==cold.book.stream,'tail redo')
    return dict(n=len(hot.public),digest=hot.seal(),fallbacks=hot.book.fallbacks,
                events_sha256=hashlib.sha256(raw).hexdigest(),
                made=sum(s.made for s in hot.public),actors=len(hot.clock))


def resource_boundaries():
    with TemporaryDirectory() as td:
        path=str(Path(td)/'limits.sqlite')
        args=(path,[('p',CASH,3)],[Fact('bank',1,('p','q'))],
              Offer('trial','local',0,9,'maker','stock'))
        stock=Stock(3,2,1)
        debt=Debt(0,2,Quantity(CASH,4),1250)
        w=Writer(*args,stocks={'bank':stock},debts={'p':debt})
        def claim(who,priority,t,n):
            return Claim(who,'wood','bank',priority,t,t+1,route('trees',(who,)),draw=n)
        out=w.commit('joint',0,(claim('p',0,0,2),claim('q',1,0,1)))
        check([x['draw'] for x in out['settled']]==[2,0] and
              out['shortfalls']['p']==0 and w.stocks['bank'].remaining==0,'double draw')
        # Failure after tentative reservations must also roll back the physical stock.
        invalid=replace(claim('p',0,1,1),end=1)
        refuse(lambda:w.commit('failed',1,(invalid,)))
        check(w.stocks['bank']==Stock(3,0,1,0) and w.cut==1,'stock rollback')
        mature=w.commit('due',2,(claim('p',0,2,2),))
        check(mature['shortfalls']=={'p':2} and w.stocks['bank'].remaining==0,
              'interest or regeneration')
        w.close()
        refuse(lambda:Writer(*args,stocks={'bank':Stock(3,3,1)}))
        refuse(lambda:Writer(*args,debts={'p':replace(debt,basis_points=0)}))
        w=Writer(*args)
        check(w.shortfalls==mature['shortfalls'] and w.stocks['bank']==Stock(3,0,1,2),
              'unrestored clocks')
        w.close()
        return dict(draws=[x['draw'] for x in out['settled']],
                    stock=mature['stocks'],shortfalls=mature['shortfalls'])


def boundaries():
    results=[]
    with TemporaryDirectory() as td:
        path=str(Path(td)/'proof.sqlite')
        a,b=setup(path),setup(path)
        expected=b.cut
        a.commit('one',1,claims())
        refuse(lambda:b.commit('two',3,[replace(c,start=3,end=4) for c in claims()],expected=expected))
        check(a.head==b.head,'stale reader')
        refuse(lambda:b.commit('overlap',1,claims()))
        refuse(lambda:b.commit('again',2,[replace(c,start=2,end=3,observed_version=7) for c in claims()]))
        check(b.cut==1 and len(b.room.public)==2,'rollback')
        counts=b.db.execute('select kind,count(*) from keys group by kind order by kind').fetchall()
        check([k for k,n in counts]==[1,2,3,4,5,6],'missing replay key')
        key,payload=b.db.execute('select k,payload from keys where scope=? and kind=1',
                                 (b.scope,)).fetchone()
        check(json.loads(key)==['one'] and json.loads(payload)==[1,1,b.root,['a','z']],
              'event key binding')
        b.db.execute('begin')
        try:
            b.db.execute('delete from keys where scope=? and kind=1',(b.scope,))
            refuse(b.reopen,'recovery accepted missing K1')
        finally:
            b.db.execute('rollback')
        b.reopen()
        check(a.head==b.head,'restored event key')
        a.close()
        b.close()
    for assertion in ('holder','no title'):
        w=Writer(':memory:',[('x','UNIT',1)],[Fact('x',1,('m',),exclude=('b',))],
                 Offer('trial','all',0,10,'s','test'))
        c=Claim('b','claim','x',0,0,1,route('h',('claim',)),(('x','b','UNIT',1),),proof=assertion)
        claim=w.commit('x',0,(c,))['settled'][0]
        check(not claim['physical'] and claim['effort']==1,'fabricated title')
        results.append(claim)
        w.close()
    check(results[0]==results[1],'title injection')
    return dict(replay_keys=counts,custody=results,resources=resource_boundaries())


if __name__=='__main__':
    if len(sys.argv)>1:
        crash(*sys.argv[1:])
    else:
        print(digest(coupled()),digest(conservation()),parity())
