"""Labels index matched T6 tests. No population key is passed to the participant."""
from .crossings import Field,Bounds,call,scene,route,check,digest,attest,measure,receipt
from dunya_wp5.periods import confront,official,funding,cycle


def panel(params):
    w=Field('bridge',())
    samples=confront(w,*params)
    g=w.book.germ('a')
    bridge=[(a.center,b.center) for a,b in g.correspondences(
        (scene('home',('v',)),scene('work',('v',))))]
    return dict(inputs=params,consequence_links=bridge,samples=[(s.at,s.words) for s in samples],
                last=measure(w,samples[-1]),seal=attest(w))


def cohorts():
    # Token availability, shared consequence, elapsed years, rotations, shelter, liquid buffer.
    designs={'Kabul':[(1,1,4,4,1,0),(0,0,45,1,0,1)],
             '1978':[(1,0,24,3,0,1),(0,1,24,1,1,0)],
             '1985':[(0,1,30,1,1,0),(1,0,30,2,0,1)],
             'Russian Liberals':[(1,0,25,3,0,1),(0,1,25,1,1,0)],
             '48':[(0,0,40,2,0,0),(0,1,40,1,1,0),(1,0,40,1,0,1),
                   (1,1,40,2,1,0),(0,0,40,1,0,1)]}
    data={}
    for label,paths in designs.items():
        data[label]=[panel(p) for p in paths]
        for p,z in zip(paths,data[label]):
            check(bool(z['consequence_links'])==bool(p[1]),'two-channel discrimination')
    rivals=[panel((token,effects,12,1,kin,buffer)) for token,effects,kin,buffer in
            [(1,0,0,1),(0,1,0,1),(0,0,0,1),(0,1,0,0),(0,1,1,0)]]
    check([z['last']['words'] for z in rivals]==[('oppose',),('oppose',),(),('accept',),('oppose',)]
          and not rivals[0]['consequence_links'] and rivals[1]['consequence_links'],'kin and cost')
    for label,group in data.items():
        check(len({v['last']['words'] for v in group})>1,label)
    return dict(topologies=data,crossed=rivals)


def gravity():
    def run(root,flip):
        w=Field('office',(),origins={'a':Bounds(initial=48)})
        early,s=official(w,root,flip)
        return dict(pending=[sum(n for _,n,_,locked in receipt(w,r).bounds.pending if locked)
                             for r in early],last=measure(w,s),cost=w.values.get('cost',0),
                    cushion=w.values['cushion'],seal=attest(w))
    a,b,steady,still=[run(i,j) for i,j in ((1,1),(0,1),(1,0),(0,0))]
    check(a['pending']==list(range(1,30)) and b['pending']==[0]*29 and
          a['last']['words']==('publish',) and b['last']['words']==('retire',)
          and a['cost']>b['cost']>0 and not steady['cost'] and not still['cost'],'period 30')
    teaching=[]
    for i in (0,1):
        w=Field('base',())
        events=funding(w,i)
        teaching.append(dict(held=sum(s.made for s in events),offers=[(s.place,s.words) for s in events],
                             seal=attest(w)))
    check(teaching[1]['held']==12>teaching[0]['held'],'funding source')
    return dict(root=a,no_root=b,steady=[steady,still],funding=teaching)


def career(anchor,peers,ceiling,lag,coupling=1):
    from dunya_wp5.periods import circulation
    w=Field('circulation',(),origins={'a':Bounds(initial=32,kinetics=(1,1,48,coupling))})
    first,events,epochs=circulation(w,anchor,peers,ceiling,lag)
    origin=measure(w,first)
    seen=[measure(w,s) for _,_,_,s in events]
    check(origin['via'] and all(r['via']==origin['via'] and not r['blocked'] for r in seen),
          'early center replacement')
    return dict(prefix=digest(w.book.stream[:first.at]),root=origin,epochs=epochs,
                sequence=[(h,q,t,s.words) for h,q,t,s in events],
                reversals=sum(bool(s.words) and s.words!=first.words for _,_,_,s in events),
                jobs=sum(s.made for _,_,_,s in events),last=seen[-1],seal=attest(w))


def currency():
    trials={k:career(*v) for k,v in dict(loss=(0,0,1,2),buffered=(1,1,0,0),
        anchor=(1,0,1,2),peer=(0,1,1,2),ownership=(0,0,0,2),
        instant=(0,0,1,0),recovery=(0,0,1,2,4)).items()}
    loss=trials['loss']
    check(len({arm['prefix'] for k,arm in trials.items() if k!='recovery'})==1 and
          loss['reversals'] and not trials['buffered']['reversals'] and not trials['peer']['reversals']
          and loss['last']['wake']>trials['recovery']['last']['wake'] and
          loss['jobs']>trials['anchor']['jobs'] and loss['jobs']>trials['ownership']['jobs'] and
          loss['epochs']!=trials['instant']['epochs'],'currency and interruption')
    return trials


def run():
    return {'ADV-BM-YE':currency(),'ADV-NORM-COHORTS':cohorts(),'ADV-GRAVITY-278K':gravity()}
