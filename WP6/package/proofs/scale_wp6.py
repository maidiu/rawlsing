"""Proof adapters. Private comparisons, resource observations and process control stay here."""
import gzip
import hashlib
import json
import multiprocessing as mp
import os
import resource
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from time import perf_counter_ns as now
from tempfile import TemporaryDirectory
from fractions import Fraction
from dataclasses import replace

from astra_wp4 import Chronicle,Result,digest,encode
from astra_wp4.bounds import Bounds
from dunya_wp4.writer import view,frozen
from dunya_wp4.world import Room,route,scene
from dunya_wp5.settle import World
from .check import check,ROOT,hash_file,refuse
from scale_wp6 import population as pop,workers,clocks
from scale_wp6.storage import B,D,Store,ARMS,key,wire,measure_path

ACTORS=1000
DAYS=365
PAIRS=11


def origin(i):
    return Bounds(kinetics=(1+i%2,1+i%3,32+i%17,2+i%4),floors=(('KCAL',2000),('CARE_MIN',30)))


def personal(book,who):
    g=book.germ(who)
    # All local rows and each embodied successor, with the original constitutional tuple.
    return hashlib.sha256(repr((book.origins.get(who),tuple(g.history.values()),g.bounds)).encode()).hexdigest()


def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)


def profile(times):
    ordered=sorted(times)
    return dict(samples=len(ordered),**{'p%d_ns'%p:ordered[(p*len(ordered)+99)//100-1]
                for p in (50,95,99)})


def prep(folder,n=ACTORS,days=DAYS):
    before=shutil.disk_usage(folder).free
    origins={str(i):origin(i) for i in range(n)}
    result,samples,elapsed=pop.generate(folder,origins,now,days)
    stats=dict(total_ns=elapsed,per_prep_us=[elapsed,1000*result['preparations']],
               peak_rss_bytes=rss(),period=profile(samples),
               free_disk_bytes=min(before,shutil.disk_usage(folder).free))
    return dict(semantic=result,benchmark=stats)


def replay5000(path):
    check(hash_file(path)=='45d2f77a40b09142656bf1332631b1f06e01132d1d79382d8c6a52766edd5bf7','trace seal')
    book=Chronicle(guard=False)
    times=[]
    with gzip.open(path) as f:
        for raw in f:
            event=json.loads(raw)
            r=event['receipt']
            v=view(event['offered'])
            y=Result(**{k:frozen(val) for k,val in r['result'].items()})
            t=now()
            commit=book.commit(r['view']['who'],v,y,tuple(event['feeds']),event['proposal'] or None)
            times.append(now()-t)
            check(encode(commit)==encode(r),'ordered archive mismatch')
    check(len(times)==5000 and not book.fallbacks,'parity')
    return dict(events=len(times),fallbacks=book.fallbacks,archive=hash_file(path)),profile(times)


def witness_clock():
    def arm(n):
        w=World('cut')
        w.issue('a','room','work',legs=(('a','CARE_MIN',1),),ticks=8,held=5)
        after=personal(w.book,'a')
        before=w.book.germ('a').bounds
        w.issue('board','desk','post'+str(n),dict(cash=n))
        check(after==personal(w.book,'a') and before.used==1,'delayed expenditure')
        h=w.head
        notice=w.issue('b','hall',str(w.values['cash']))
        w.issue('a','room','reply',seen=(notice.at,))
        linked=personal(w.book,'a')
        w.act('a',scene('night',ticks=8,rest=8))
        after_sleep=w.book.germ('a').bounds
        check(before.wake and not after_sleep.wake,'recovery')
        return dict(world=h,off=after,on=linked,wake=(before.wake,after_sleep.wake))
    left,right=arm(1),arm(2)
    check(left['world']!=right['world'] and left['off']==right['off'] and
          left['on']!=right['on'],'off-channel change')
    def private(side,allow):
        w=World('receipt')
        for j in range(2):
            w.act('a',route('h',('x'+str(j),'y'+str(j)),side,outward=False))
        before=w.head
        s=w.act('a',scene('h',('east','west')),allowed=allow)
        if s.made:
            w.settle(s,(('cleared.'+s.words[0],1),))
        return before,w.head
    changes=[private(i,True) for i in range(2)]
    denied=[private(i,False) for i in range(2)]
    check(changes[0][0]==changes[1][0] and changes[0][1]!=changes[1][1] and
          all(x==y for x,y in denied),'unsettled private effect')
    from .fixtures import train
    w=Room()
    train(w,'a','desk')
    offer=w.book.ask('a',scene('desk',('serve',))).motion.openings[0]
    # A measured external depletion projection. No writeback into an organism.
    ledger=clocks.Quantity(clocks.CASH,6)
    lower=clocks.Quantity(clocks.CASH,4)
    cliff=replace(offer,distance=Fraction(lower.amount),rate=Fraction(lower.amount-ledger.amount,2))
    check(not clocks.deadline(cliff,3) and clocks.deadline(cliff,4),'deadline')
    return dict(public=[left,right],settled=changes,denied=denied,cliff=(cliff.distance,cliff.rate))


def flood(store,save):
    packets=pop.sequence()
    if save:
        store.archive('flood',packets)
    else:
        packets=store.recover('flood')
    results=[]
    for seq in packets:
        room,n,action=pop.ordered(seq)
        missed=room.book.germ('one').index.drops
        check(missed and action==('old',) and not room.book.fallbacks,'lost power')
        results.append(dict(since=n,trigger=n>=3,drops=missed,action=action,
                            head=personal(room.book,'one')))
    check([v['since'] for v in results]==[2,3] and Counter(x[1] for x in packets[0])==
          Counter(x[1] for x in packets[1]),'order erased')
    return results


class Interrupted(Exception):
    pass


def window(folder,kind,index,days=DAYS):
    path=folder.joinpath(kind+'.db')
    start=index*days//PAIRS+1
    end=(index+1)*days//PAIRS
    store=Store(path,kind)
    check(store.state()[0]==start-1,'wrong predecessor')
    timings={k:[] for k in ARMS}
    counters=Counter()
    transfers=[]
    heads=[]
    memory=[]
    peak=0
    footprint={k:dict(peak_rss_bytes=0,durable_bytes=0) for k in ARMS}
    free=shutil.disk_usage(folder).free
    with folder.joinpath('offers').open('rb') as tape:
        tape.seek(json.loads(folder.joinpath('offsets').read_bytes())[start-1])
        for day in range(start,end+1):
            rows=json.loads(next(tape))
            arm=ARMS[(day-start)%len(ARMS)]
            t=now()
            if arm in ('cold','restart'):
                store.close()
                store=Store(path,kind)
                counters['barriers']+=1
                check(store.state()[0]==day-1,'lost prefix')
                counters['cold_reads']+=1
            if arm=='cold' and day>1:
                for a in range(4):
                    old=store.events((day+a)%len(rows))
                    counters['cold_reads']+=len(old)
                    check(len(old)==day-1,'archive misses')
            def extra(db):
                added=[]
                if day==1 or day==days//PAIRS+1:
                    found=flood(db,day==1)
                    memory.append(found)
                    added.append(found)
                    counters['cold_reads']+=int(day!=1)
                if arm=='transfer':
                    # Partition 100 named demotions over the 11 windows' transfer dates.
                    dates=list(range(start+3,end+1,len(ARMS)))
                    j=dates.index(day)
                    lo=index*100//PAIRS
                    length=(index+1)*100//PAIRS-lo
                    for n in range(lo+j*length//len(dates),lo+(j+1)*length//len(dates)):
                        actor=n%len(rows)
                        result=pop.transfer(db,day,actor,origin(actor),personal)
                        added.append(result)
                        transfers.append((day,actor,key(result)))
                        counters.update(promotions=1,demotions=1,cold_reads=2*day+1)
                return added
            if arm=='restart':
                def fail(phase):
                    if phase=='before':
                        raise Interrupted()
                try:
                    store.apply(day,rows,counters,interrupt=fail)
                except Interrupted:
                    counters.update(retries=1,aborts=1,barriers=1,discarded=len(rows))
                else:
                    raise AssertionError('failed to interrupt')
                store.close()
                store=Store(path,kind)
                check(store.state()[0]==day-1,'torn batch')
                counters['cold_reads']+=1
            seal=store.apply(day,rows,counters,extra)
            if arm in ('contention','restart'):
                if arm=='restart':
                    store.close()
                    store=Store(path,kind)
                    counters.update(cold_reads=1,barriers=1)
                check(store.apply(day,rows,counters)==seal,'ack retry')
            heads.append(seal)
            timings[arm].append(now()-t)
            peak=max(peak,measure_path(path))
            pages=store.db.execute('pragma page_count').fetchone()[0]
            size=store.db.execute('pragma page_size').fetchone()[0]
            footprint[arm].update(peak_rss_bytes=rss(),durable_bytes=pages*size)
    # Independently verify derivatives by dropping the index and replaying the facts.
    state=store.attest()
    counters.update(cold_reads=1,barriers=1)
    before=store.state()
    store.close()
    resident=path.stat().st_size
    store=Store(path,kind)
    check(store.state()==before and key(store.read())==state['edges'],'restart seal')
    store.close()
    timing=dict(arms={k:dict(profile(v),**footprint[k]) for k,v in timings.items()},
                samples_ns=timings,peak_rss_bytes=rss(),
                durable_bytes=resident,peak_footprint_bytes=peak,
                free_disk_bytes=min(free,shutil.disk_usage(folder).free))
    return dict(semantic=dict(span=(start,end),state=state,counters=dict(counters),
                transfers=transfers,flood=memory,ordered=heads),benchmark=timing)


def child(args):
    flags=['-B']+(['-O'] if sys.flags.optimize else [])
    return subprocess.run([sys.executable,*flags,'-m','proofs.scale_wp6',*map(str,args)],
                          cwd=ROOT,capture_output=True)


def launch(*args):
    proc=child(args)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode()[-2000:])
    return json.loads(proc.stdout)


def offsets(folder):
    data=[]
    with (folder/'offers').open('rb') as f:
        while True:
            at=f.tell()
            if not f.readline():
                break
            data.append(at)
    (folder/'offsets').write_text(wire(data))




def job(packet):
    return os.getpid(),workers.prepare(packet)


def crashed(path,phase,claims):
    def kill(stage):
        if phase==stage:
            os._exit(73)
    workers.decide(path,claims,kill)


def recover_workers(folder):
    claims=workers.proposals()
    inputs=[(0,c,()) for c in claims]
    serial=[workers.prepare(t) for t in inputs]
    ctx=mp.get_context('spawn')
    gate=ctx.Barrier(4)
    # A barrier per task makes it impossible for a single fast process to handle the batch.
    with ProcessPoolExecutor(max_workers=4,mp_context=ctx,initializer=setup_pool,initargs=(gate,)) as pool:
        work=[pool.submit(simultaneous,t) for t in inputs]
        arrivals=[f.result() for f in as_completed(work)]
    check(len({pid for pid,r in arrivals})==4,'worker coverage')
    parallel=[r for pid,r in arrivals]
    check(sorted(serial,key=repr)==sorted(parallel,key=repr),'preparation drift')
    arms=[workers.decide(folder/'serial',serial),workers.decide(folder/'parallel',parallel),
          workers.decide(folder/'reverse',list(reversed(parallel)))]
    for stage in ('before','after'):
        path=folder/stage
        proc=ctx.Process(target=crashed,args=(path,stage,parallel))
        proc.start()
        proc.join()
        check(proc.exitcode==73,'missing process death')
        w=workers.opening(path)
        check(w.cut==int(stage=='after'),'wrong commit boundary')
        w.close()
        arms.append(workers.decide(path,serial))
    check(len(set(map(encode,arms)))==1,'worker byte drift')
    rotate=workers.decide(folder/'rotated',[workers.prepare((0,c,())) for c in workers.proposals(1)])
    check(rotate['ledger']!=arms[0]['ledger'],'permanent priority')
    late=[(9,'debit',1),(10,'freeze',1),(11,'request',1)]
    ordered=workers.effective(late)
    other=workers.effective([(12,'debit',1),*late[1:]])
    check(ordered==workers.effective(reversed(late)) and not ordered[-1][2] and other[1][2],
          'delivery order')
    keys=['serial','parallel','reverse','pre_commit_death','post_commit_death']
    return dict(world={k:digest(v) for k,v in zip(keys,arms)},K5=arms[0]['K5'],
                ledger=arms[0]['ledger'],discarded=arms[0]['discarded'],concurrent=4,
                replay_keys={k:digest(v) for k,v in arms[0]['keys'].items()},
                rotated=rotate['ledger'],effective=[ordered,other],retries=len(arms)-3)


def setup_pool(gate):
    simultaneous.gate=gate


def simultaneous(packet):
    simultaneous.gate.wait(timeout=60)
    return job(packet)


def parity_failure(folder):
    with StoreTrial(folder) as w:
        rows=[[0,0,2,1,1,1,1,1,2100,60,1,'causal-record']]
        w.apply(1,rows,Counter())
        refuse(lambda:w.apply(1,[],Counter()))
        idle=[[0,0,2,2,1,0,0,0,1800,0,1,'unexerted']]
        charged=Counter()
        w.apply(2,idle,charged)
        check(charged['no_approach']==1 and not charged['discarded'],'idle is not a conflict')
        refuse(lambda:w.apply(3,[[0,0,2,2,1,0,1,1,2100,60,2,'fabricated']],Counter()))
        w.db.execute("update facts set day=3 where k='food'")
        refuse(w.read)


class StoreTrial:
    def __init__(self,folder):
        self.store=Store(folder/'negative',D)
    def __enter__(self):
        return self.store
    def __exit__(self,*args):
        self.store.close()


if __name__=='__main__':
    op,path,*args=sys.argv[1:]
    folder=Path(path)
    if op=='prep':
        result=prep(folder)
    elif op=='window':
        result=window(folder,args[0],int(args[1]))
    else:
        raise ValueError(op)
    print(wire(result))
