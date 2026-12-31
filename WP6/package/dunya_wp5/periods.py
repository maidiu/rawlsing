"""Temporal offers. Names of populations and interpretations stay outside the world."""
from dunya_wp4.world import scene,route
from .encounters import call,reinforce


def cycle(w,who,place,material,stake,years,cue):
    for i in range(years):
        v=route(place,(material+str(i),),cues=(cue,),ticks=4,rest=2)
        call(w,who,v,key=stake)
    for i in range(2):
        call(w,who,scene(place,('test'+str(i),),(cue,),ticks=4,rest=2),key=stake)


def confront(w,overlap,common,years,changes,shelter,reserve,lock=4):
    """Different durations, material consequences and offstage access at the same final test."""
    a='a'
    cycle(w,a,'home','x','k',2,'old')
    cycle(w,a,'work','y','k' if common else 'j',2,'current')
    cycle(w,a,'hall','z','r',2,'open')
    call(w,a,route('home',('loss',),cues=('ban',)),key='k',strain=(0,lock,lock))
    faces=[]
    for year in range(years):
        token=str((year*changes)//years)
        x=w.issue('post','square',token)
        call(w,a,scene('home',('voice',),('ban',),ticks=4,rest=2),(x.at,),key='k')
        # A protected counter-practice continues separately during the same interval.
        if shelter and year%3==0:
            reinforce(w,a,'work',('w'+str(year),),0,'kin',('current',),'k' if common else 'j')
        if year%max(1,years//5)==0 or year+1==years:
            cue=('current',) if overlap and token=='0' else ()
            v=scene('work',('oppose',),cue,ticks=5,rest=1,
                    handles=None if shelter or reserve else ())
            h=scene('hall',('accept',),('open',) if token!='0' else (),ticks=5,rest=1)
            faces.append(call(w,a,scene('cut',sites=(v,h),ticks=5)))
    return faces


def official(w,root,flip):
    w.issue('office','desk','deposit',{'cushion':27800000,'risk':1})
    if root:
        cycle(w,'a','file','r','k',2,'record')
        notice=call(w,'desk',route('gate',('fee',),local=('k',)),key='k',gain=-1)
        call(w,'a',scene('file',('risk',),('fee',),budget=0,local=('k',)),(notice.at,),key='k')
    cycle(w,'a','archive','a','l',2,'date')
    earlier=[]
    for i in range(29):
        x=w.issue('office','desk','retain',{'cushion':w.values['cushion']-1000})
        v=scene('file',('publish',),('fee',),ticks=4,rest=2)
        earlier.append(call(w,'a',v,(x.at,),key='k'))
    change=w.issue('office','desk','review',{'risk':int(not flip)})
    fee=('fee',) if w.has('risk') else ()
    choices=(scene('file',('publish',),fee,load=5,ticks=8),
             scene('archive',('retire',),handles=None if flip else (),ticks=8))
    s=call(w,'a',scene('cut',sites=choices,ticks=8))
    if s.made:
        w.issue('office','desk','close',dict(cost=s.effort,cushion=w.values['cushion']-s.effort),
                (('a','UNIT',s.effort),),seen=(s.at,))
    return earlier,s


def funding(w,independent):
    for site in ('debt','temple'):
        cycle(w,'a',site,'s','d',2,'open')
        payment=w.issue('pool' if independent else 'desk','fund','grant',{'alternative':int(independent)})
        v=route(site,('challenge',),cues=('bill',))
        loss=0 if w.has('alternative') else 4
        call(w,'a',v,(payment.at,),strain=(0,loss,loss))
    return [call(w,'a',scene(site,(str(i),),('bill',),ticks=4,rest=1))
            for i in range(6) for site in ('debt','temple')]


def breach(w,fine):
    for a in ('a','b','c'):
        cycle(w,a,'hall','x','d',2,'old')
        call(w,a,route('hall',('risk',),cues=('rule',)),strain=(0,2,2))
    posted=call(w,'seed',route('hall',('cross',),local=('d',)),gain=-1 if fine else 1)
    result=[]
    for a in ('a','b','c'):
        v=scene('hall',('try',),('rule','open'),local=('d',),budget=0)
        obs=call(w,a,v,(posted.at,) if posted.made else ())
        posted=call(w,a,scene('hall',('cross',),('rule','open'),local=('d',)))
        result.append((obs,posted))
    return result


def circulation(w,anchor,peers,ceiling,lag,periods=9):
    """Two forms compete for a public slot. A desk can appropriate a successful variant.
    Recent local witnesses can contest the desk's account of which form is excluded.
    """
    for j in range(2):
        reinforce(w,'a','studio',('outside'+str(j),'inside'+str(j)),0,'m',('start',),'k')
    call(w,'a',scene('studio',('free','fixed')),key='k')
    debut=call(w,'a',scene('studio',('free','fixed')),key='k')
    w.issue('desk','market','list',{'currency':1,'owned':0,'debt':0,'jobs':int(debut.made)})
    editions=[1]
    trials=[]
    for i in range(periods):
        # An earned desk share or another person covering the shift buys rest.
        sale=w.issue('desk','market','cede',{'owned':1},allowed=not ceiling and w.has('jobs'))
        aid=w.issue('m','home','share',{'debt':0},intervals=(1,4,1),allowed=anchor)
        if aid.made:
            call(w,'a',route('home',('tap',),intervals=(1,4,1),sync=(1,4,1)),(aid.at,))
        hours=8 if aid.made or w.has('owned') else max(2,4-w.values['debt'])
        call(w,'a',scene('night',ticks=hours,rest=hours))
        quota=1+int(not w.has('owned') and not aid.made)+int(w.values['debt']>0)
        for j in range(quota):
            quoted=editions[max(0,len(editions)-1-lag)]
            channel=w.issue('post','hall',str(quoted))
            # A direct report of material exclusion supersedes a circulating token.
            report=w.issue('peer','hall','1',allowed=peers,seen=(channel.at,))
            source=report if report.made else channel
            pos=int(source.words[0])
            forms=('free','fixed')
            view=scene('studio',(forms[1-pos],forms[pos]),('start',),ticks=6,held=5)
            s=call(w,'a',view,(source.at,),key='k')
            if s.made:
                adopted=forms.index(s.words[0])
                w.issue('desk','market','copy',{'currency':adopted,'jobs':w.values['jobs']+1},
                        seen=(s.at,))
                editions.append(adopted)
            trials.append((hours,quoted,source.at,s))
        if not sale.made and not aid.made:
            w.issue('desk','market','charge',{'debt':w.values['debt']+int(s.made)},allowed=s.made,
                    seen=(s.at,) if s.made else ())
    return debut,trials,editions
