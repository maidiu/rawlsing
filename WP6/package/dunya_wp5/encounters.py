"""Channels, contingent cooperation, and local repeated offers."""
from dunya_wp4.world import scene,route
from .settle import World


def call(w,a,view,seen=(),**kw):
    if seen:
        view=w.see(view,tuple(seen))
    s=w.act(a,view,**kw)
    w.settle(s)
    return s


def pool(w,actor,partner,request,site,key,available,renewable):
    """A contribution and a distinct accepting action must precede use and renewal."""
    offer=w.issue(partner,site,'lend',{'pledge':1},allowed=available and request.made,
                  seen=(request.at,) if request.made else ())
    if not offer.made:
        return (None,)*4
    join=w.issue(actor,site,'sign',{'pledge':0,'pool':1},allowed=offer.made and key,
                 seen=(offer.at,) if offer.made else ())
    serve=w.issue(partner,site,'serve',{'pool':0,'used':1},allowed=join.made,
                  seen=(join.at,) if join.made else ())
    refill=w.issue(partner,site,'bring',{'pool':1},allowed=serve.made and renewable,
                   seen=(serve.at,) if serve.made else ())
    return tuple(x.at if x.made else None for x in (offer,join,serve,refill))


def reinforce(w,actor,site,items,position,peer,cues=(),key='d',strain=()):
    e=w.issue(peer,'side',items[position])
    return call(w,actor,route(site,items,position,cues=cues),(e.at,),key=key,strain=strain)


def contest(w,actors,turns,linked):
    last={}
    for j in range(turns):
        new={}
        for a,b in (actors,actors[::-1]):
            source=last.get(b)
            marks=('edge'+str(j),)
            loss=int(linked and source is not None and source.made)
            new[a]=call(w,a,route('line',marks,cues=(b,) if loss else ()),
                        (source.at,) if loss else (),strain=(0,loss,loss))
        last=new
    return [call(w,a,scene('line',('cross',),(b,))) for a,b in (actors,actors[::-1])]
