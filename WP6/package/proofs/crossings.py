"""Matched histories. Only this evaluator reads local receipts and private evidence."""
from .fixtures import *
from cei_wp5.fields import Field,service_rules,establish,shift,renew
from dunya_wp5.encounters import call,pool,reinforce,contest
from .institutions import divest


def measure(w,s):
    r=receipt(w,s)
    b=r.bounds
    return dict(at=s.at,words=s.words,effort=s.effort,via=r.motion.via,blocked=r.motion.blocked,
                pressure=[t.pressure for t in r.motion.traces],pending=b.pending,
                shock=r.motion.shock,error=b.error,rise=b.rise,tail=b.tail,wake=b.wake,
                estimate=b.estimate,ceiling=b.ceiling,excess=b.excess,wear=b.wear,width=b.width,
                used=b.used,rest=b.rest,seen=r.view.seen)


def age(penalty,belonging,loss):
    w=Field('peer',())
    for i in range(2):
        reinforce(w,'a','reply',('t'+str(i),'u'+str(i)),0,'m',('safe',))
    for i in range(2):
        call(w,'a',scene('reply',('x'+str(i),'b'),('safe',)))
    early=digest(w.book.stream)
    peer=call(w,'p',route('circle',('question',),local=('d',)),gain=-penalty)
    call(w,'a',scene('reply',('a','b'),('risk',),local=('d',),budget=0),(peer.at,))
    if loss:
        call(w,'a',route('reply',('warning','ok'),cues=('risk',)),(peer.at,),strain=(0,loss,loss))
    if belonging:
        for i in range(2):
            reinforce(w,'a','reply',('p'+str(i),'r'+str(i)),1,'p',('risk',))
    first=call(w,'a',scene('reply',('care','hostile'),('risk',)))
    for i in range(6):
        call(w,'a',scene('reply',('a'+str(i),'b'),('risk',)))
    safe=call(w,'a',scene('reply',('care','hostile'),('safe',)))
    return dict(early=early,public=measure(w,first),safe=measure(w,safe),seal=attest(w))


def galilee(blame=False,sign=True,morning=1,key=True,contributor=True,renewal=True):
    w=Field('village',())
    if sign:
        for i in range(2):
            pair(w,'a','b','share',i)
    trouble=call(w,'a',route('shift',('end',),ticks=12,held=11),strain=(0,5,5))
    msg=call(w,'b',route('door',('stop',),local=('d',)),gain=-1 if blame else 1)
    call(w,'a',scene('share',('a','b','c'),('limit',),budget=0,local=('d',)),(msg.at,))
    rest(w,'a',8)
    request=call(w,'a',scene('share',('u','v','w'),('limit',),ticks=4,held=4-3*morning))
    chain=pool(w,'a','b',request,'common',key,contributor,renewal)
    later=w.issue('c','square','name',allowed=bool(chain[2]),seen=(chain[2],) if chain[2] else ())
    return dict(exhaustion=trouble.effort,grievance=receipt(w,trouble).result.strain,
                request=measure(w,request),chain=chain,articulation=later.at if later.made else None,
                reserve=w.values.get('pool',0),seal=attest(w))


def blocked(w,p='x',n=6,loss=6):
    call(w,'a',route(p,('l',),cues=('risk',)),key='k',strain=(0,loss,loss))
    for j in range(n):
        s=call(w,'a',scene(p,('t',),('risk',)),key='k')
    return s


def fanon(loss=6,restraint=False,sync=None,joint=False,day=False):
    w=Field('rooms',())
    for p,key in [('x','k'),('y','k'),('z','j')]:
        train(w,'a',p,key=key)
    if day:
        for j in range(3):
            call(w,'a',scene('y',('day'+str(j),)),key='k')
    s=blocked(w,loss=loss)
    if restraint:
        call(w,'a',route('y',('l',),cues=('risk',)),key='k',strain=(0,4,4))
    if sync is not None:
        peer=w.issue('b','side','tap',intervals=(1,4,1))
        v=route('drum',('tap',),intervals=(1,4,1) if sync else (4,1,4),
                sync=(1,4,1),ticks=3,rest=1)
        beat=call(w,'a',v,(peer.at,))
    else:
        beat=s
    if joint:
        # Joint witnessed action earns a new institutional channel at the same stake.
        chain=pool(w,'a','b',w.issue('a','site','ask'),'site',True,True,True)
        if chain[-1]:
            for i in range(2):
                call(w,'a',route('common',('pledge'+str(i),),cues=('open',)),(chain[-1],),key='k')
    v=scene('f',sites=(scene('y',('spill',),('risk',)),scene('common' if joint else 'z',('rebuild',),('open',))))
    action=call(w,'a',v)
    return dict(tonic=measure(w,s),beat=measure(w,beat),choice=measure(w,action),seal=attest(w))


def exile(loss=True,shared=False,accessible=True):
    w=Field('places',(),origins={'a':Bounds(initial=24)})
    sites=('home','school','clinic')
    for p in sites:
        train(w,'a',p)
        for i in range(2):
            call(w,'a',scene(p,(p+str(i),)))
    before=digest(w.book.stream)
    retained=() if loss else sites
    pulse=(1,4,1)
    peer=w.issue('b','side','tap',intervals=pulse)
    v=scene('camp',anchors=retained,intervals=pulse if shared else (),
            sync=pulse if shared else ())
    first=call(w,'a',v,(peer.at,) if shared else ())
    for j in range(3):
        second=call(w,'a',v,(peer.at,) if shared else ())
    # Separate access to the carrier from the right to reuse the stored refrain.
    reply=call(w,'a',route('tent',('tap',),intervals=pulse) if shared else scene('tent'),
               (peer.at,) if shared else (),allowed=shared and accessible)
    chain=pool(w,'a','b',reply,'oven',True,True,True)
    for j in range(4):
        work=call(w,'a',scene('camp',anchors=retained,ticks=4,rest=3 if chain[-1] else 0,
                              intervals=pulse if shared else ()),(peer.at,) if shared else ())
    return dict(before=before,first=measure(w,first),crisis=measure(w,second),
                last=measure(w,work),chain=chain,seal=attest(w))


def lift(drop,wear):
    w=Field('lift',(),origins={'a':Bounds(initial=48)})
    train(w,'a','q',key='j')
    for i in range(2):
        pair(w,'a','b','p',i,key='k')
    for i in range(8):
        call(w,'a',route('shift',('t',),ticks=120,held=89,rest=0 if wear else 30),
             strain=(0,4,4) if wear else ())
    call(w,'a',route('p',('hurt','b','c'),cues=('lock',)),strain=(0,3,3))
    peer=w.issue('b','cue','ok')
    s=call(w,'a',route('p',('lift','b','c'),cues=('lock','plus')),(peer.at,),strain=(drop,drop,0))
    f=call(w,'a',scene('f',sites=(scene('p',('try','now','go')),scene('q',('old',)))))
    return dict(overcome=measure(w,s),next=measure(w,f),seal=attest(w))


def exit_arm(door,food,linked):
    w=Field('paths',())
    train(w,'a','leave')
    w.issue('b','place','release',dict(site=door,meal=food))
    s=call(w,'a',scene('leave',('decline',),handles=None if w.has('site') and w.has('meal') else ()))
    rivals=contest(w,('x','y'),5,linked)
    return dict(exit=s.words,rivals=[measure(w,r) for r in rivals],seal=attest(w))


def run():
    peers=[age(*args) for args in [(0,0,0),(1,0,0),(1,1,0),(1,1,3)]]
    check(len({r['early'] for r in peers})==1 and
          [r['public']['words'] for r in peers]==[('care',),(),('hostile',),('hostile',)]
          and [r['safe']['words'] for r in peers]==[('care',)]*3+[('hostile',)],'peer retest')
    arms={'full':galilee(),'blame':galilee(blame=True)}
    for k in ('sign','morning','key','contributor','renewal'):
        arms[k]=galilee(**{k:False})
    g=arms['full']
    check(len({(a['exhaustion'],a['grievance']) for a in arms.values()})==1 and
          all(g['chain']) and g['chain'][2]<g['articulation'] and g['reserve']==1 and
          all(not arms[k]['chain'][2] for k in ('blame','sign','morning','key','contributor'))
          and arms['renewal']['chain'][2] and not arms['renewal']['reserve'],'prior co-action')
    free,captured=divest()
    arms['post_origin']=dict(distributed=free['distributed']['renewed'],licensed=captured['licensed']['exit'])
    channel=dict(gated=fanon(),open=fanon(loss=0),restraint=fanon(restraint=True),
                 joint=fanon(joint=True),day=fanon(day=True,loss=0),
                 phased=fanon(sync=True),staggered=fanon(sync=False))
    high=channel['gated']
    a,b=channel['phased']['beat'],channel['staggered']['beat']
    for k in ('rise','tail'):
        check(high['tonic'][k]>channel['open']['tonic'][k] and 0<a[k]<b[k],k)
    check((a['used'],a['rest'])==(b['used'],b['rest']) and high['choice']['words']==('spill',)
          and high['choice']['pressure'][0]>0 and channel['open']['choice']['words']!=('spill',)
          and all(channel[k]['choice']['words']==('rebuild',) for k in ('restraint','joint'))
          and channel['day']['choice']['words']==('spill',) and not channel['day']['tonic']['tail'],
          'horizontal transfer')
    channel['plane2']=captured['licensed']['extraction']
    travel,isolated,open_arm,shut=[exile(*k) for k in [(False,),(True,),(True,True),(True,True,False)]]
    check(len({r['before'] for r in (travel,isolated,open_arm,shut)})==1 and
          not travel['first']['shock'] and not travel['last']['error']
          and isolated['first']['shock']>open_arm['first']['shock'] and
          isolated['crisis']['rise']>open_arm['crisis']['rise'] and
          isolated['last']['error']>shut['last']['error']>open_arm['last']['error'] and
          open_arm['last']['estimate']>shut['last']['estimate'] and
          open_arm['last']['width']>shut['last']['width'] and
          open_arm['chain'][-1] and not shut['chain'][-1],'rupture and reuse')
    base,buffered,worn=[lift(*k) for k in [(0,0),(6,0),(6,1)]]
    check(buffered['overcome']['excess']>0==worn['overcome']['excess'] and
          buffered['overcome']['ceiling']>worn['overcome']['ceiling'] and
          buffered['next']['words'] and not worn['next']['words'] and not base['next']['words'],
          'overshoot')
    exits=[]
    for i in (0,1):
        for j in (0,1):
            for k in (0,1):
                arm=exit_arm(i,j,k)
                check(bool(arm['exit'])==bool(i and j) and
                      all(bool(r['blocked'])==bool(k) for r in arm['rivals']),'exit and countercue')
                exits.append(((i,j,k),arm))
    return {'ADV-AGE12':peers,'ADV-GALILEE':arms,'ADV-FANON':channel,
            'ADV-DEMARTINO':dict(travel=travel,isolated=isolated,shared=open_arm,closed=shut),
            'ADV-BELOUSSOV':dict(base=base,buffered=buffered,worn=worn,exits=exits)}
