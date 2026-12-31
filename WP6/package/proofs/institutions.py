"""Intervene on means, witnessed acts and effective rights on common cuts."""
from dataclasses import replace
from cei_wp5.fields import Field,Relation,Index,establish,service_rules,renew,shift
from cei_wp5.fields import transfer_veto,exercise_veto
from cei_wp5 import apparatus as ap
from .fixtures import train,scene,attest,check,refuse,digest
from .withdrawal import run as withdrawal


def report(w):
    end=w.compare()
    return dict(steps=w.comparisons,journal=w.events,scope=w.scope,rules=w.rules,
                head=w.head,seal=attest(w),end=end,
                invalidations=w.warm.invalidations)


def handover(**kw):
    w=Field('D',service_rules())
    intervention=kw.pop('remove',{})
    enforce=kw.pop('enforce',True)
    contributor=kw.pop('refill',True)
    establish(w,**kw)
    if intervention:
        old=w.warm.edges['credited']
        if 'veto' in intervention:
            check(transfer_veto(w,'board','council','registrar'),'witness')
            refuse(lambda:exercise_veto(w,'board',1))
            exercise_veto(w,'council',intervention['veto'])
        else:
            w.issue('board','office','amend',intervention)
        fresh=w.warm.edges['credited']
        w.warm.edges['credited']=old
        refuse(lambda:w.warm.read(w.head))
        w.warm.edges['credited']=fresh
        check(old['open'] and not fresh['open'] and old['support']!=fresh['support'],'stale relation')
        refuse(lambda:Index.restore(b'[]',w.rules,w.scope,w.head))
    first=shift(w,enforce)
    after=renew(w,contributor)
    return dict(first=first,renewed=after['routes'],stock=w.values,contest=report(w))


def renewal_cut(witness):
    w=Field('D',service_rules())
    establish(w)
    first=shift(w)
    check(first['credit'] and w.values['reserve']==1,'first service')
    changed=transfer_veto(w,'board','council',witness)
    if changed:
        exercise_veto(w,'council',1)
    else:
        refuse(lambda:exercise_veto(w,'council',1))
    check(w.has('key') and w.has('rule') and not w.has('founder'),'fixed means')
    renew(w)
    after=dict(w.values)
    if changed:
        check(transfer_veto(w,'council','board','registrar'),'return transfer')
        exercise_veto(w,'board',0)
        renew(w)
    reopened=dict(w.values)
    second=shift(w)
    check(second['credit'] and reopened['reserve']==2 and (after['reserve']==1)==changed,
          'veto effect on replenishment')
    return dict(transfer=changed,after=after,reopened=reopened,first=first,
                second=second,contest=report(w))


def experiments():
    rows=dict(delegation=handover(),copy=handover(delegation=False),
              no_fine=handover(delegation=False,enforce=False),
              genesis=handover(genesis=True),ablated=handover(genesis=True,origin=False),
              no_contributor=handover(genesis=True,contribute=False),
              no_refill=handover(refill=False))
    for key,v in [('key',0),('busy',1),('reserve',0),('issue',0),('veto',1)]:
        rows[key]=handover(remove={key:v})
    for key in ('genesis','delegation'):
        check(rows[key]['first']['credit'] and 'credited' in rows[key]['renewed'] and
              rows[key]['stock']['reserve']==2,'handover')
    for key in ('key','busy','reserve','ablated','no_contributor'):
        check(not rows[key]['first']['performed'],key)
    for key in ('copy','veto','issue','no_fine'):
        r=rows[key]['first']
        check(r['performed'] and r['unpaid']==30 and not r['credit'] and
              r['fine']==(key!='no_fine'),key)
    check(not rows['key']['first']['entry'] and 'renew' not in rows['veto']['renewed'] and
          rows['no_refill']['stock']['reserve']==1,'separated layers')
    b=Field('B',(Relation('audit',(('archive',1,None),('sponsor',1,None))),
                 Relation('craft',(('skill',1,None),))))
    train(b,'maker','craft')
    s=b.act('maker',scene('craft',('garment',)))
    b.settle(s,(('skill',1),))
    b.issue('host','archive','file',dict(archive=1,sponsor=1))
    check('audit' in b.compare()['routes'],'archive')
    b.issue('host','archive','remove',dict(archive=0))
    check(set(b.compare()['routes'])=={'craft'},'skill loss')
    c=Field('C',(Relation('clinic',(('liquid',100,None),('cover',30,None)),(('a','CARE_MIN',30),)),
                 Relation('debt',(('liquid',20,None),))))
    c.issue('fund','site','deposit',dict(liquid=100,cover=30))
    check('clinic' in c.compare()['routes'],'credit')
    c.issue('lender','site','call',dict(liquid=c.values['liquid']-20),(('fund',ap.CASH,20),))
    check(set(c.compare()['routes'])=={'debt'},'collision')
    return dict(D=rows,B=report(b),C=report(c),
                veto_cycles=[renewal_cut(x) for x in ('registrar','board')])


def economy():
    labels=(('clearing','custody'),('basing','aid'),('tax','provision'),
            ('lobby','electorate'),('containment','renewal'))
    rows={}
    for i,(x,y) in enumerate(labels):
        cut=2001+i
        a=ap.Warrant(x,'q'+str(i),'c',cut-2,cut,'shared')
        b=replace(a,local=y,first=cut,last=cut+1)
        def run(z,n):
            w=Field('P3',())
            unit=('USD_CLEARING_CENTS','UNIT',ap.CASH,'UNIT','KCAL')[i]
            result=ap.collide(w,a,z,cut,n,4+i,5,2+i,unit)
            result['seal']=attest(w)
            return result
        refuse(lambda:run(replace(b,first=cut+1),7))
        refuse(lambda:run(replace(b,thing='other'),7))
        clash,slack=run(b,7),run(b,12+i)
        check(clash['participants'][1]['settled'][2]>0==slack['participants'][1]['settled'][2]
              and all(len(p['accounts'])==3 and all(len(t)==10 for t in p['accounts'].values())
                      for p in clash['participants']),'apparatus')
        rows[x]=[clash,slack]
    cleavage=[]
    for q in (0,2):
        w=Field('cut',())
        v=ap.cleavage(w,('a','b'),('b','c'),q)
        cleavage.append(dict(v,seal=attest(w)))
    check(cleavage[0]['joint_cut'] and not cleavage[1]['joint_cut'] and
          cleavage[1]['left']==['c'],'cleavage')
    return dict(collisions=rows,cleavage=cleavage)


def dissent():
    common=[3,3,1,1,4,1,1,0,0]
    people={x:common.copy() for x in 'abcdefghijklmn'}
    for x,i,n in [('c',0,0),('d',1,0),('e',2,0),('f',3,0),('g',4,0),('h',5,4),
                  ('i',6,0),('j',7,1),('k',8,1)]:
        people[x][i]=n
    def arm(slots,rights,missing=('l',)):
        w=Field('F',(Relation('allocate',(('association',1,None),)),))
        w.issue('office','desk','authorize',dict(association=int('b' in rights)))
        w.compare()
        v=ap.funnel(w,people,slots,rights,missing)
        return dict(v,contest=report(w))
    lo,hi,rights,frame=arm(1,'ak'),arm(20,'ak'),arm(20,'abkl'),arm(20,'abkl',())
    check(len(hi['flow'][2]['through'])>len(lo['flow'][2]['through']) and
          hi['exercised']==lo['exercised']==['a'] and rights['exercised']==['a','b']
          and 'allocate' in rights['contest']['end']['routes'] and 'l' in frame['exercised'],'funnel')
    return dict(low=lo,high=hi,delegated=rights,PYAT_instrument_restored=frame)


def demonstration():
    arms={}
    for name,params in [('rota',(1,1,1)),('slogan',(1,0,1)),('no_tool',(1,1,0)),
                        ('no_channel',(0,1,1)),('siege',(1,1,1,3)),('internal',(1,1,1,0,3)),
                        ('contracted',(1,1,1,2))]:
        w=Field('E',(Relation('service',(('tool',1,None),('served',1,None))),))
        v=ap.demonstrate(w,*params)
        arms[name]=dict(v,contest=report(w))
    check([len(r['witnesses']) for r in arms.values()]==[9,6,7,5,3,1,9] and
          len({r['origin'] for k,r in arms.items() if k!='internal'})==1 and
          all(bool(r['service'])==('service' in r['contest']['end']['routes']) for r in arms.values()),
          'ladder')
    return arms


def bypass():
    w=Field('E',(Relation('external',(('support',1,None),)),))
    train(w,'local','work')
    rows=[]
    for n in (60,0,60):
        w.issue('desk','office','change',dict(support=0,bypass=n))
        data=ap.inspection(w,w.values['bypass'])
        data['routes']=w.compare()['routes']
        rows.append(data)
    x,y,z=rows
    check(x['disruption']==0 and y['disruption']==60 and len(y['paths'])==2 and
          y['support'] and not z['support'] and y['skill']==z['skill']==('inspection',),'bypass')
    schedules=[]
    for bypass,cover,substitute in ((0,60,90),(0,0,90),(60,0,90),(0,0,0)):
        t=Field('E',(Relation('through',(('bypass',60,None),)),))
        t.issue('desk','office','set',dict(bypass=bypass))
        result=ap.disruption(t,cover,substitute=substitute)
        schedules.append(dict(result,contest=report(t)))
    a,b,c,d=schedules
    check(a['output']==b['output']==c['output']==180>d['output']==120 and
          a['support'] and not b['support'] and b['displaced']==60 and
          not a['displaced'] and not c['displaced'],'feasible alternatives')
    return dict(open=x,closed=y,contest=report(w),schedules=schedules),dict(
        before=y,restored=z,seal=attest(w))


def divest():
    results={}
    for name,options in [('local',(True,1,False)),('collapse',(False,1,False)),
                         ('capture',(True,1,True)),('unfunded',(True,0,True))]:
        w,r=ap.succession(('west','east'),*options,'new')
        results[name]=dict(r,contest=report(w))
    good,lost,bad,rival=results.values()
    check(len(good['cycle'])==2 and len(good['renewed'])==2 and
          'founder' not in good['after'] and len(lost['cycle'])==1 and not lost['renewed'],'divest')
    check(len(bad['before'])==2 and not bad['exit'] and rival['exit'] and bad['external']==4
          and bad['custody']['livelihood'] and bad['custody']['enforce'],'capture')
    arms=[]
    for names in [('east',),('west',),('west','east')]:
        w,r=ap.succession(('west','east'),True,1,False,'new',withdraw=names)
        check(len(r['renewed'])==2-len(names) and len(r['cycle'])==(2 if len(names)==1 else 0),
              'successor monopoly')
        arms.append(dict(withdraw=names,result=r,seal=attest(w)))
    w,broken=ap.succession(('west','east'),True,1,True,'new',rail_open=False)
    check(broken['external']==2 and len({a for a,at in good['cycle']})==2,'drain interruption')
    broken['seal']=attest(w)
    return dict(distributed=good,collapse=lost,withdrawals=arms),dict(
        licensed=bad,unfunded=rival,broken_rail=broken)


def run():
    trials=experiments()
    c17,c18=bypass()
    c23,c24=divest()
    return dict(C15=dissent(),C16=demonstration(),C17=c17,C18=c18,C23=c23,C24=c24,
                C26=withdrawal()),trials,economy()
