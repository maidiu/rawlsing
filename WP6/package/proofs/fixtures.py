from dataclasses import replace
from astra_wp4 import digest, Chronicle
from astra_wp4.bounds import Bounds
from dunya_wp4.world import Room, scene, route
from .check import check,refuse


def train(w,a,p,slot=0,n=2,items=1,key='d',gain=1,**kw):
    out=[]
    for i in range(n):
        marks=tuple(f'{p}.{i}.{j}' for j in range(items))
        out.append(w.act(a,route(p,marks,slot,**kw),key,gain))
    check(all(s.made for s in out),('formation failed',a,p))
    return out


def pair(w,a,b,p,n,middle=1,mask=False,reverse=False,items=None,key='d',size=3):
    words=items or tuple(f'{p}{n}.{j}' for j in range(size))
    track=f'{p}.{n}'
    first=w.act(a,route(p,words,0,track=track),key=None)
    reply=route(p,words,middle,0,track=track)
    if not reverse:
        reply=w.see(reply,(first.at,))
    second=w.act(b,reply,key=None,feeds=(first.at,))
    if mask or reverse:
        third=w.act(a,scene(p,words,ticks=1))
    else:
        last=w.see(route(p,words,size-1,middle,track=track),(second.at,),(first.at,))
        third=w.act(a,last,key,feeds=(second.at,))
    return first,second,third


def rest(w,a,t=32):
    return w.act(a,scene('rest',ticks=t,rest=t))


def receipt(w,s):
    return w.book.stream[s.at-1].receipt


def attest(w):
    check(not w.book.fallbacks,'fallback')
    cold=Chronicle.replay(w.book.stream,indexed=False,origins=w.book.origins)
    check(cold.stream==w.book.stream,'cold divergence')
    return w.seal()


def packet(w,a,v,*cuts):
    return dict(packet=digest(w.book.interpret(a,v)),take=[list(c) for c in cuts])
