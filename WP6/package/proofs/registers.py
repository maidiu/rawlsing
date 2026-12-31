"""X vectors specify room conditions. Morphology is read off receipts after the fact."""
from itertools import product
from .fixtures import *
from .rooms import observe
from .crossings import measure
from dunya_wp5.encounters import call
from dunya_wp5.periods import breach
from cei_wp5.fields import Field
from dunya_wp4.metabolism import Arena


def weather(work,penalty,relief=0,days=6):
    w=Field('work',(),origins={'a':Bounds(initial=48)})
    train(w,'a','home')
    for j in range(2):
        call(w,'a',scene('home',('hold'+str(j),)))
    train(w,'a','post')
    first=4
    prior=measure(w,w.public[first-1])
    primary=receipt(w,w.public[first-1]).motion.chosen.opening.proved
    call(w,'a',route('home',('wrong',),cues=('x',)),strain=(0,2,2) if penalty else ())
    peer=w.issue('b','else','door')
    samples=[]
    for i in range(days):
        s=call(w,'a',scene('home',('x',),('x',)))
        u=scene('home',('post.0.0',),('x',),access=(5,) if work else ())
        v=call(w,'a',u,proposal=packet(w,'a',u,(5,0,1)) if work else None)
        if relief:
            rest(w,'a',relief)
        samples.append((receipt(w,s).motion.blocked,receipt(w,v).motion.cuts,
                        receipt(w,v).bounds.wear))
    return dict(held=primary,initial=prior,samples=samples,final=measure(w,w.public[-1]),seal=attest(w))


def migration(contact):
    w=Field('arenas',())
    train(w,'a','one')
    for j in range(2):
        call(w,'a',scene('one',('new'+str(j),)))
    for j in range(2):
        p=w.issue('chorus','two','two.'+str(j)+'.0',intervals=(1,3,1))
        if contact:
            call(w,'a',route('two',p.words,intervals=(1,3,1),sync=(1,3,1)),(p.at,))
        else:
            call(w,'a',scene('two'))
    cuts=[]
    if contact:
        for i in range(2):
            items=('one.'+str(i)+'.0','two.'+str(i)+'.0')
            ref=w.public[4+2*i+1].at
            # Last two observed exercises by the entrant were the responses to the chorus.
            q=w.issue('chorus','two',items[1],intervals=(1,3,1),seen=(ref,))
            v=w.see(scene('new',items,access=(i+1,i+5),intervals=(1,3,1)),(q.at,),(ref,))
            s=call(w,'a',v,proposal=packet(w,'a',v,(i+1,0,1),(i+5,0,1)))
            cuts.append(receipt(w,s).motion.cuts)
    result=[]
    for i in range(3):
        for place,items in [('new',('x'+str(i),'y'+str(i))),('one',('z'+str(i),))]:
            s=call(w,'a',scene(place,items))
            result.append([place,s.words,[o.proved for o in receipt(w,s).motion.openings]])
    return dict(composed=cuts,echo=observe(w,'a')[0]['response'],final=result,seal=attest(w))


def morphology(vector,isolate=False):
    w=Field('arena',())
    x=Arena(*vector)
    train(w,'a','prior')
    for j in range(x.reserve):
        call(w,'a',scene('prior',('keep'+str(j),)))
    phases=[]
    violations=[]
    routes=[]
    for day in range(9):
        last=w.last['a']
        v=route('post',('answer',),intervals=(2,4,2))
        if w.book.project(last):
            v=w.see(v,(last,))
        s=call(w,'b',v)
        hall=x.offer(w,'a',day,'b',day%3)
        # Recoverable violations depend on the cost of enforcement, anonymity and access.
        if day%3==1:
            crowded=max(0,x.closure-x.shelter)
            public=x.closure>x.shelter or x.enforcement==0
            toll=x.enforcement*crowded
            payout=max(0,x.enforcement-1)*crowded
            display=route('hall',('breach',),outward=public,intervals=(2,5,2) if payout else ())
            move=call(w,'a',display,strain=(0,toll,max(0,toll-payout)))
            if payout and move.made:
                w.issue('b','desk','grant',{'disbursed':w.values.get('disbursed',0)+payout},
                        (('desk','UNIT',payout),),seen=(move.at,) if move.words else ())
            violations.append((move.at,move.words,toll,payout))
        if x.closure and x.closure==x.shelter and x.reserve<=x.closure:
            # A private exit competes with a watched room. Neither has a forced route.
            main=scene('hall',('say','here'),ticks=2,handles=())
            quiet=scene('away',('still',),ticks=2,rest=2)
            leave=call(w,'a',scene('cross',sites=(main,quiet),ticks=2))
            routes.append(leave.place)
        if not isolate and x.shelter and last in v.seen and s.made and (
                x.turnover or day%max(1,x.closure)==0):
            reply=w.see(route('side',(str(day),),intervals=(2,4,2)),(s.at,),(last,))
            call(w,'a',reply)
        if x.turnover and day%x.turnover==0 or not x.turnover and day%3==0:
            place='side' if x.shelter else 'hall'
            v=scene(place,('prior.0.0',),cues=(str(day*x.turnover),),access=(1,),
                    outward=x.closure<=x.shelter)
            call(w,'a',v,proposal=packet(w,'a',v,(1,0,1)))
        if day in (2,5,8):
            phases.append(observe(w,'a'))
    return dict(vector=vector,phases=phases,measured=observe(w,'a'),violations=violations,
                routes=routes,disbursed=w.values.get('disbursed',0),seal=attest(w))


def phases():
    w=Field('phases',())
    train(w,'a','prior')
    for i in range(2):
        p=w.issue('b','hall','tap',intervals=(1,4,1))
        call(w,'a',route('hall',('cue'+str(i),),intervals=(1,4,1),sync=(1,4,1)),(p.at,))
    a=observe(w,'a')
    rest(w,'a',16)
    automatic=[]
    for i in range(3):
        s=call(w,'a',scene('hall',('new'+str(i),),ticks=4,rest=2))
        automatic.append(measure(w,s))
    b=observe(w,'a')
    v=scene('hall',('prior.0.0','cue0'),access=(1,3))
    s=call(w,'a',v,proposal=packet(w,'a',v,(1,0,1),(3,0,1)))
    return dict(A=a,B=b,C=observe(w,'a'),auto=automatic,final=receipt(w,s).motion.cuts,seal=attest(w))


VECTORS=((2,2,1,1,0),(1,2,1,1,3),(2,0,2,1,1),(2,1,1,2,0),(0,0,1,2,0),
         (0,2,0,3,1),(1,1,1,1,1),(2,0,1,1,3),(1,2,0,1,2))


def run():
    labels=('Scott','Gilroy','Mbembe','Herzfeld','Locke','Khan','Gullestad','Hobsbawm-Ranger','De Martino-Noyes')
    contrasts={a:morphology(x) for a,x in zip(labels,VECTORS)}
    isolated=morphology(VECTORS[0],True)
    check(len({digest(r['measured']) for r in contrasts.values()})==9 and
          contrasts['Scott']['measured'][0]['response']>isolated['measured'][0]['response'],
          'Y morphology')
    check(contrasts['Mbembe']['disbursed']>contrasts['Locke']['disbursed'] and
          contrasts['Gilroy']['measured'][0]['response']>contrasts['Scott']['measured'][0]['response']
          and 'away' in contrasts['Gullestad']['routes'],'exposure, distribution, exit')
    stages=phases()
    check(len(stages['final'])==2 and stages['A'][0]['intervals'] and
          all(r['words'] and not r['wake'] for r in stages['auto']),'rearticulation')
    cascades=[]
    for fine in (0,1):
        w=Field('cascade',())
        chain=breach(w,fine)
        check(all(s.made!=bool(fine) for o,s in chain),'breach')
        check(all(receipt(w,c[0]).view.seen==(b[1].at,) for b,c in zip(chain,chain[1:])) if not fine
              else all(not receipt(w,o).view.seen for o,s in chain[1:]),'cascade attribution')
        cascades.append(dict(pairs=[(measure(w,o),measure(w,s)) for o,s in chain],seal=attest(w)))
    arms=[weather(i,j) for i,j in product((0,1),repeat=2)]
    wear=[r['final']['wear'] for r in arms]
    diff=wear[3]-wear[2]-wear[1]+wear[0]
    free=weather(1,0,3)
    recovery=weather(1,1,48)
    check(diff>0 and wear[3]>max(wear[:3]) and all(r['held'] for r in arms) and
          all(b and t for b,t,n in arms[3]['samples']) and not free['final']['wake']
          and recovery['final']['wear']<wear[3],'interaction')
    cross,control=migration(True),migration(False)
    check(cross['echo']==2 and len(cross['composed'])==2 and all(len(t)==2 for t in cross['composed']) and
          all(any(proved) for p,words,proved in cross['final'][-2:]) and
          not control['final'][-2][1] and control['final'][-1][1],'two registers')
    return dict(arenas=contrasts,offstage_removed=isolated,phases=stages,breach=cascades,
                work_by_penalty=arms,wear=wear,difference_of_differences=diff,
                bilingual=free,recovery=recovery,migration=cross,no_contact=control)
