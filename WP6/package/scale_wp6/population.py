"""Fixed-date preparation tape and replayable custody for named bearers."""
from hashlib import sha256
import json
from pathlib import Path
from astra_wp4 import digest,Chronicle,Result
from dunya_wp4.ledger import require
from .clocks import BeatClock,face,UNITS


def generate(folder,origins,now,days=365):
    start=now()
    clock=BeatClock(origins)
    feed=sha256()
    timings=[]
    preps=0
    with Path(folder).joinpath('offers').open('wb') as f:
        for day in range(1,days+1):
            t=now()
            rows=clock.step(day)
            body=json.dumps(rows,separators=(',',':')).encode()+b'\n'
            f.write(body)
            feed.update(body)
            preps+=len(rows)
            timings.append(now()-t)
    result=clock.summary()
    require(result['receipts']==preps==days*len(origins),'prepare count')
    result.update(days=days,preparations=preps,actors=len(origins),tape=feed.hexdigest())
    return result,timings,now()-start


def restore_actor(who,origin,entries):
    book=Chronicle(origins={who:origin},guard=False)
    levels=(0,0)
    prior=b''
    for day,row in enumerate(entries,1):
        i,room,rest,load,version,effort,made,credit,k,m,paid,h=row
        v=face(day,room,rest,load,version)
        y=Result(bool(made),(0,1-made,1-made),(),tuple(zip(UNITS,levels,(k,m))))
        r=book.commit(who,v,y)
        prior=sha256(prior+repr(r).encode()).digest()
        require(prior.hex()==h and effort==r.motion.effort,'archive transition')
        levels=(k,m)
    return book


def membership(bearer):
    require(type(bearer) is str and bearer,'quantile subtraction is not a bearer')
    return bearer


def transfer(store,day,actor,origin,local_seal):
    """Withdraw one named bearer. Recreate exclusively from the durable key and journal."""
    from dunya_wp4.metabolism import Register
    from dunya_wp4.ledger import Ledger,Debt,Quantity
    from .storage import key,wire
    who=membership(str(actor))
    entries=store.events(actor)
    require(len(entries)==day,'missing day')
    before=restore_actor(who,origin,entries)
    schedule=Register({who:60})
    claimed=[schedule.reserve(who,0,60,office,8) for office in ('east','west')]
    require(sum(claimed)==1 and schedule.reserve(who,120,180,'promise',0),'hour allocation')
    bank=Ledger([('desk','LOCAL_CURRENCY_MINOR',16)])
    bank.post(60,[('desk',who,'LOCAL_CURRENCY_MINOR',8)])
    debt=Debt(day,day+30,Quantity('LOCAL_CURRENCY_MINOR',6),15)
    def packet(book,register,payments,liability):
        return dict(who=who,day=day,head=local_seal(book,who),active=register.active[who],
                    paid=payments.journal,owed=(liability.origin,liability.maturity,
                    liability.principal.sort,liability.principal.amount,liability.basis_points))
    saved=packet(before,schedule,bank,debt)
    stamp=key(saved)
    schedule.leave(who)
    require(who not in schedule.active and who in schedule.cold,'duplicate membership')
    store.db.execute('insert into custody values(?,?,?,?)',(actor,day,wire(saved),stamp))
    del before,schedule,entries,bank,debt,saved
    raw,h=store.db.execute('select packet,seal from custody where actor=?',(actor,)).fetchone()
    data=json.loads(raw)
    require(key(data)==h==stamp and data['who']==who,'lost custody')
    register=Register({})
    minutes,claims,fees=data['active']
    register.cold[who]=(minutes,tuple(map(tuple,claims)),tuple(map(tuple,fees)))
    register.enter(who)
    pay=Ledger([('desk','LOCAL_CURRENCY_MINOR',16)])
    for at,a,b,u,n in data['paid']:
        pay.post(at,[(a,b,u,n)])
    start,end,unit,amount,bps=data['owed']
    due=Debt(start,end,Quantity(unit,amount),bps)
    after=restore_actor(who,origin,store.events(actor))
    require(key(packet(after,register,pay,due))==stamp,'demotion drift')
    require(not register.reserve(who,0,60,'again',8) and
            register.reserve(who,60,120,'second',8),'disjoint slot')
    require(len(pay.journal)==1 and pay.balances[who,'LOCAL_CURRENCY_MINOR']==8,'double payment')
    # A promoted participant actually re-enters a linked encounter.
    from dunya_wp4.world import route,scene
    from dataclasses import replace
    contact=route('second',('call',))
    source=after.commit('host',contact,Result(True,(),(),(('d',0,1),)))
    at=len(after.stream)
    linked=replace(route('second',('answer',)),seen=(at,),beside=after.project(at))
    response=after.commit(who,linked,Result(True,(),(),(('d',0,1),)))
    require(response.issued and not after.fallbacks,'promotion')
    return stamp,local_seal(after,who),register.active[who],pay.journal


def ordered(packet):
    from dunya_wp4.world import Room,scene,route
    room=Room(limit=8)
    for row in packet:
        kind,word=row
        v=scene(word,('cue',)) if kind=='noise' else route(kind,(word,))
        room.act('one',v)
    passed=0
    for s in room.public:
        if s.place=='desk' and s.made:
            passed=0 if s.words==('renew',) else passed+1
    signal=room.act('one',scene('skill',('old',)))
    return room,passed,signal.words


def sequence():
    return [[('skill','first'),('skill','second')]+[('desk',x) for x in changes]+
             [('noise','site'+str(i)) for i in range(128)] for changes in
            [('refuse','renew','refuse','refuse'),('renew','refuse','refuse','refuse')]]
