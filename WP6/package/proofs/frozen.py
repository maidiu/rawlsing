"""Read the frozen inventory as data only. Exercise new mechanisms on synthetic surfaces."""
from itertools import permutations
from pathlib import Path
import json
from .fixtures import *
from .development import expression,recognition
from .ledger_wp4 import setup,claims
from .contingency_wp4 import trial
from .check import ROOT,hash_file
from dunya_wp4.metabolism import Contact
from dunya_wp4.continuity import Lineage
from dunya_wp4.ledger import Ledger
from dunya_wp4.writer import Writer,Fact,Offer,Claim


def treadle(order):
    w=Room()
    stock=Ledger([('treadle','UNIT',1)])
    won=[]
    for priority,a in sorted(order):
        s=w.act(a,route('loom',('sew',)),allowed=stock.can([('treadle',a,'UNIT',1)]))
        if s.made:
            stock.post(s.at,[('treadle',a,'UNIT',1)])
            won.append(a)
    s=w.act('Mariam',route('desk',('sum',)))
    check(won==['Salwa'] and s.made,'independent fallback')
    return attest(w)


def stages():
    w=Room()
    train(w,'m','loom')
    w.act('s',route('hall',('call',)))
    a=w.act('m',scene('loom',('hem',)))
    r=receipt(w,a)
    before=digest(w.book.stream)
    last=w.book.undo()
    changed=digest(w.book.stream)
    refuse(lambda:w.book.germ('m').receive(last.receipt))
    w.book.redo(last)
    check(before!=changed and digest(w.book.stream)==before,'surgery')
    b=w.act('m',scene('loom',('rework',)))
    c=w.act('m',scene('loom',('late',),ticks=1,held=1))
    row=(len(r.motion.openings),r.motion.via,r.motion.effort,r.issued,
        tuple(w.book.germ('m').centers[1].exercise),receipt(w,b).motion.parents)
    check(all(row) and r.ref in row[-1] and not c.made and not c.effort,'exercise')
    return dict(six=row,zero_time=c.words,cut=changed,restored=before)


def observation(mode):
    w=Room()
    r=w.act('Rima',route('math',('four',)))
    if mode!=2:
        v=scene('math',('four',))
        w.act('Mariam',w.see(v,(r.at,)) if not mode else v)
    mid=digest(w.book.stream)
    s=w.act('Mariam',scene('math',('five',)))
    check(not s.words,'unearned skill')
    return digest(receipt(w,r)),mid,attest(w)


def ground():
    w=Room()
    train(w,'m','hall')
    before=digest(w.book.stream)
    entry=scene('hall',('join',))
    normal=w.book.ask('m',entry)
    e=w.book.undo()
    cut=w.book.ask('m',entry)
    w.book.redo(e)
    check(not cut.words and normal.words==w.book.ask('m',entry).words,'changed support')
    unknown=Room()
    unknown.act('m',scene('hall',('heard',)))
    check(not unknown.act('m',entry).words,'coherent rival')
    evidence=tuple(digest(e) for e in w.book.stream)
    missing=evidence[:-1]
    check(len(evidence)-len(missing)==1 and before==digest(w.book.stream),'evidentiary loss')
    a=w.act('m',replace(entry,handles=()))
    b=w.act('m',entry)
    prior=digest(w.book.germ('m').history.copy())
    w.act('authority',route('else',('close',)))
    check(prior==digest(w.book.germ('m').history.copy()),'remote edit')
    c=w.act('m',replace(entry,handles=()))
    w.act('m',route('hall',('rebuke',),cues=('hostile',)),strain=(0,4,4))
    d=w.act('m',replace(entry,milieu=('hostile',)))
    f=w.act('m',entry)
    check([a.made,b.made,c.made,d.made,f.made]==[False,True,False,False,True],'closure')
    return dict(available=normal.words,cut=cut.words,missing=len(evidence)-len(missing),
                opposition=receipt(w,d).motion.blocked,restored=f.words,unseen=prior,seal=attest(w))


def tacit():
    w=Room()
    train(w,'m','hall')
    w.act('m',route('hall',('try',),cues=('risk',)),strain=(0,2,2))
    r=w.act('r',route('tea',('laugh',)))
    v=scene('hall',('voice',),('risk','company'),local=('k',))
    silent=w.act('m',w.see(v,(r.at,)),changes=(('k',0,1),))
    absent=w.act('m',scene('hall',('voice',),('risk',)))
    back=w.act('m',replace(v,local=()))
    check(not silent.words and not silent.effort and not absent.words and back.words,'quiet exception')
    return dict(quiet=silent.changes,absent=absent.words,back=back.words,seal=attest(w))


def routine(detailed):
    w=Room()
    bank=Ledger([('store','UNIT',21)])
    train(w,'m','loom')
    held=[]
    for i in range(21):
        a=w.act('s',route('desk',(str(i),)))
        if detailed:
            s=w.act('m',scene('loom',(str(i),),ticks=2,rest=1))
            if s.made:
                bank.post(a.at,[('store','done','UNIT',1)])
            held.append(len(tuple(w.book.germ('m').openings(scene('loom',('x',))))[0].proved))
    if not detailed:
        bank.post(21,[('store','done','UNIT',21)])
        rest(w,'m',42)
    return bank.balances['done','UNIT'],held,len(w.book.stream),attest(w)


def adults():
    rows=[]
    for name,slot in zip(('Tariq','Khalil','Faris'),range(3)):
        w=Room()
        train(w,name,'field',slot=slot,items=3)
        w.act('peer',route('hall',('question',)))
        s=w.act(name,scene('field',('a','b','c')))
        rows.append((name,s.words,attest(w)))
    check(len({r[1] for r in rows})==3,'abduction')
    return rows


def birth(join):
    w=Room()
    train(w,'Mariam','cloth')
    youth=digest(w.book.stream)
    m,b=w.encounter('Mariam',route('h',('ask',)),'peer',route('h',('reply',),handles=None if join else ()))
    line=Lineage(w)
    refuse(lambda:line.deliver('Nadia',()))
    signs=()
    if m.made and b.made:
        line.begin(m,b)
        for j in range(4):
            line.period('Mariam',12,10,0)
        s=w.act('Mariam',route('h',('hold',)))
        signs=Contact(w).provide(s,'Nadia','h',('Mariam','Nadia'),2,1)
        infant=line.deliver('Nadia',signs)
        check(receipt(w,infant).bounds.wear==8,'somatic coupling')
        refuse(lambda:line.deliver('Nadia',signs))
        check(not infant.words and not receipt(w,infant).view.beside,'contact identity')
    later=w.act('Mariam',scene('cloth',('new',)))
    check(later.made and digest(w.book.stream[:2])==youth,'youth')
    return youth,tuple(w.clock),signs,attest(w)


def hearth(precedence,orient=None):
    w=Room()
    first=w.act('m',scene('h',('feed','eat')))
    for i in range(2):
        for slot in range(2):
            w.act('m',route('h',(f'x{i}',f'y{i}'),slot,cues=(str(slot),)))
    w.act('n',route('call',('ask',)))
    L=Ledger([('loom','UNIT',1)])
    denied=w.act('m',route('h',('cook',)),allowed=L.balances['food','UNIT']>0)
    wage=w.act('m',route('loom',('hem',)))
    if wage.made:
        L.post(wage.at,[('loom','food','UNIT',1)])
    v=scene('h',('feed','eat'),() if precedence is None else (str(precedence),))
    if orient is not None:
        require_ground=tuple(o for o in w.book.germ('m').openings(v) if o.center==orient)
        if not require_ground:
            raise ValueError('unearned priority')
        v=replace(v,milieu=require_ground[0].cues)
    s=w.act('m',v)
    if s.words:
        L.post(s.at,[('food',s.words[0],'UNIT',1)])
    check(not first.made and not denied.made,'unearned')
    return s.words,L.balances['food','UNIT'],attest(w)


def run():
    d={}
    inventory=json.loads((ROOT.parent/'authority'/'frozen.json').read_text())
    check(len(inventory['courts'])==13 and inventory['files']==47,'inventory')
    d[1]=inventory['courts']
    a=[treadle(order) for order in permutations(((1,'Salwa'),(2,'Mariam'),(3,'Rima')))]
    check(len(set(a))==1,'priority')
    d[2]=[a,recognition(False),recognition(True)]
    d[3]=stages()
    t=d[4]=[observation(i) for i in range(3)]
    check(len({x[0] for x in t})==1 and len({x[1] for x in t})==3,'witness arms')
    w=setup(':memory:')
    w.commit('one',1,claims())
    head=w.head
    w.reopen()
    check(w.head==head,'cold')
    d[5]=head
    prior=digest(w.room.book.stream)
    refuse(lambda:w.room.book._people['a'].settle(w.room.book.ask('a',scene('else')),
           __import__('astra_wp4').Result(False,())))
    check(prior==digest(w.room.book.stream),'foreign writer')
    d[6]=prior
    w.close()
    d[7]=ground()
    d[8]=[expression(True),expression(False)]
    d[9]=tacit()
    a,b=d[10]=[routine(True),routine(False)]
    check(a[0]==b[0]==21 and a[1][:3]==[1,2,3] and not b[1] and a[2]>b[2],'compression')
    d[11]=adults()
    a,b=birth(False),birth(True)
    check('Nadia' not in a[1] and 'Nadia' in b[1] and a[0]==b[0],'birth')
    gains=[trial(k,0)['gain'] for k in ('linked','yoked')]
    check(gains[0]>gains[1],'voice')
    d[12]=[a,b,gains]
    t=d[13]=[hearth(i) for i in (0,1,None)]+[hearth(None,i) for i in (2,3)]
    refuse(lambda:hearth(None,999))
    check([x[0] for x in t]==[('feed',),('eat',),(),('feed',),('eat',)],'orient')
    return {str(k):v for k,v in d.items()}


if __name__=='__main__':
    print(digest(run()))
