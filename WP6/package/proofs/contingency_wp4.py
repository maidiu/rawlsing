"""Two balanced variations and actual paired encounters. No condition on a View."""
from .fixtures import *


def trial(kind,flip,omit=False,new=False):
    w=Room()
    rest(w,'n',32)
    rest(w,'m',32)
    patterns=((1,13,1),(13,1,13))
    def test(stage):
        rows=[]
        for j in range(8):
            p=j%2
            person='q' if new and stage else 'm'
            a=w.act(person,route('cue',(str(j),),intervals=patterns[p]))
            u=w.see(scene('pulse',(f'L{stage}{j}',f'R{stage}{j}'),
                   intervals=patterns[p],ticks=2,rest=1),(a.at,))
            n=w.act('n',u)
            rows.append((n.words,u.matter[p^flip],n.effort))
        return dict(completed=sum(words==(target,) for words,target,c in rows),
                    nonresponse=sum(not words for words,target,c in rows),
                    unattempted=sum(not c for words,target,c in rows),actual=rows)
    before=None if omit else test(0)
    stimuli=[]
    for i in range(16):
        slot=i%2
        tags=('l'+str(i),'r'+str(i))
        u=route('pulse',tags,slot,ticks=2,rest=1)
        n=w.act('n',u,key=None)
        emitted=tags.index(n.words[0])
        p=(emitted^flip if kind=='linked' else (i//2)%2)
        signal=patterns[p] if kind!='clock' else (7,7,7)
        m=w.act('m',w.see(route('cue',(str(i),),intervals=signal),(n.at,)))
        # A second independent opportunity closes the same interval after the partner moves.
        v=route('pulse',tags,slot,ticks=2,rest=1,intervals=signal)
        w.act('n',w.see(v,(m.at,),(n.at,)))
        stimuli.append(signal)
    rest(w,'n',4)
    after=test(1)
    return dict(before=before,after=after,stimuli=stimuli,elapsed=w.clock['n'],
                gain=after['completed']-(before['completed'] if before else 0),seal=attest(w))


def access(mask,provision=8,novel=1):
    w=Room()
    for i in range(2):
        w.act('m',route('h',('service',)))
        w.act('n',scene('h',local=('k',)),changes=(('k',i*provision,(i+1)*provision),))
        pair(w,'m','n','joint',i,novel,mask,size=4)
    probe=w.act('m',scene('joint',('a','b','c','d')))
    return dict(response=probe.words,relief=w.level['n','k'],parents=receipt(w,probe).motion.parents,
                seal=attest(w))


def run():
    groups=[]
    for flip in range(2):
        linked,yoked,clock=[trial(k,flip) for k in ('linked','yoked','clock')]
        omitted=trial('linked',flip,True)
        transfer=trial('linked',flip,new=True)
        check(sorted(linked['stimuli'])==sorted(yoked['stimuli']) and
              linked['elapsed']==yoked['elapsed']==clock['elapsed'],'unmatched')
        check(linked['gain']>max(yoked['gain'],clock['gain']) and omitted['gain']>0 and
              transfer['gain']==linked['gain'],('contingency',flip,
              [x['gain'] for x in (linked,yoked,clock,omitted,transfer)]))
        groups.append(dict(linked=linked,yoked=yoked,clock=clock,omitted=omitted,new=transfer))
    seen,hidden=access(False),access(True)
    check(seen['relief']==hidden['relief'] and seen['parents'] and
          not hidden['response'] and seen['response']==('a','b','d'),'response ablation')
    from .ledger_wp4 import boundaries
    seen['rights']=boundaries()
    return groups,dict(visible=seen,masked=hidden)


if __name__=='__main__':
    print(digest(run()))
