"""Material histories. Signals grant neither title nor another person's participation."""
from dataclasses import dataclass
from .ledger import require
from .world import scene,route


class Contact:
    def __init__(self,room):
        self.room=room
        self.work=[]
        self.periods=[]
        self.responses=[]

    def provide(self,surface,to,place,present,quality,threshold):
        require(0<surface.at==len(self.room.public) and self.room.public[-1] is surface
            and surface.actor!=to and {surface.actor,to}<=set(present)
            and surface.place==place and surface.made and surface.effort>0
            and all(r[0]!=surface.at for r in self.work),'unfunded contact')
        require(type(quality) is int and type(threshold) is int,'fixed units')
        self.work.append((surface.at,surface.actor,to,surface.effort))
        return (str(quality),) if quality>=threshold else ()

    def aggregate(self,start,end,who,to,minutes):
        require(0<=start<end and 0<minutes<=end-start and who!=to,'period')
        require(not any(a==who and start<hi and lo<end for lo,hi,a,*_ in self.periods),'overlap')
        self.periods.append((start,end,who,to,minutes))

    def available(self,to,people,at):
        paths={a for _,end,a,b,n in self.periods if b==to and end<at}
        paths.update(a for t,a,b,n in self.work if b==to and t<at)
        for t,a,b,ok in self.responses:
            if t<at and b==to:
                if ok:
                    paths.add(a)
                else:
                    paths.discard(a)
        return tuple(sorted(paths.intersection(people)))

    def possible(self,who,to,present,minutes):
        return (to in present and minutes>0 and
            len({t for t,a,b,n in self.work if a==who and b==to and n>0})>=2)


class Access:
    """Title, enforcement, temporary penalty and succession each have a clock."""
    def __init__(self,room,ledger,site):
        self.room,self.ledger,self.site=room,ledger,site
        self.read={}
        self.title=None
        self.enforced=-1
        self.penalty={}
        self.transfer=None
        self.terms=set()
        self.petitions={}
        self.enactments=[]
        self.earned={}
        self.paid=set()

    def _use(self,s,verb):
        require(self.room.public[-1] is s and s.place==self.site and s.made
                and s.words==(verb,) and s.at not in self.paid,'absent act')
        if verb!='inspect':
            require(0<self.read.get(s.actor,0)<s.at,'unread')
        self.paid.add(s.at)

    def inspect(self,s):
        self._use(s,'inspect')
        self.read[s.actor]=s.at

    def install(self,s):
        require(self.title is None,'existing title')
        legs=[(s.actor,'board','LOCAL_CURRENCY_MINOR',1),(s.actor,self.site,'KCAL',2)]
        require(self.ledger.can(legs),'unbacked installation')
        self._use(s,'install')
        self.ledger.post(s.at,legs)
        self.title=s.actor
        self.enforced=s.at+4
        self.enactments.append(s.at)

    def maintain(self,s):
        require(s.actor==self.title,'no title')
        legs=[(s.actor,'board','LOCAL_CURRENCY_MINOR',1)]
        require(self.ledger.can(legs),'unfunded')
        self._use(s,'maintain')
        self.ledger.post(s.at,legs)
        self.enforced=max(self.enforced,s.at)+4
        self.enactments.append(s.at)

    def contribute(self,s):
        legs=[(s.actor,'commons','KCAL',1)]
        require(self.ledger.can(legs),'unfunded')
        self._use(s,'contribute')
        self.ledger.post(s.at,legs)

    def petition(self,s,eligible,quorum):
        require(self.title and s.actor in eligible and s.actor not in self.petitions
                and 1<quorum<=len(set(eligible)),'signature')
        self._use(s,'petition')
        self.petitions[s.actor]=s.at
        if len(self.petitions)>=quorum:
            self.title=None
            self.transfer=None
            self.petitions.clear()

    def suspend(self,s,who,ticks,present):
        require(s.actor==self.title and who in present and ticks>0,'no authority')
        legs=[(s.actor,'board','LOCAL_CURRENCY_MINOR',2)]
        require(self.ledger.can(legs),'unfunded')
        self._use(s,'suspend')
        self.ledger.post(s.at,legs)
        self.penalty[who]=s.at+ticks

    def open(self,who,at):
        return at>self.penalty.get(who,-1) and (who==self.title or at>self.enforced)

    def offer(self,s,to,until):
        require(s.actor==self.title and until>s.at,'no transfer')
        self._use(s,'offer')
        self.transfer=(s.actor,to,s.at,min(until,s.at+4))

    def accept(self,s):
        require(self.transfer is not None,'absent offer')
        a,b,t,until=self.transfer
        require(self.title==a and s.actor==b and t<self.read.get(b,0)<s.at<=until,'expired')
        self._use(s,'accept')
        self.ledger.post(s.at,[(b,a,'LOCAL_CURRENCY_MINOR',1)])
        self.title=b
        self.transfer=None

    def contract(self,s):
        self._use(s,'sign')
        self.terms.add(s.actor)

    def withdraw(self,s):
        require(s.actor in self.terms,'no contract')
        self._use(s,'leave')
        self.terms.remove(s.actor)

    def earn(self,s,amount):
        require(s.actor in self.terms and s.at>self.penalty.get(s.actor,-1),'no work')
        self._use(s,'work')
        self.ledger.post(s.at,[(self.site,s.actor,'LOCAL_CURRENCY_MINOR',amount)])
        self.earned[s.actor]=self.earned.get(s.actor,0)+amount

    def pool(self,s,n):
        require(0<n<=self.earned.get(s.actor,0),'unfunded')
        self._use(s,'pool')
        self.ledger.post(s.at,[(s.actor,'pool','LOCAL_CURRENCY_MINOR',n)])
        self.earned[s.actor]-=n

    def draw(self,s,n):
        require(s.actor in self.earned and s.at<=self.penalty.get(s.actor,-1),'no interruption')
        self._use(s,'draw')
        self.ledger.post(s.at,[('pool',s.actor,'LOCAL_CURRENCY_MINOR',n)])


class Calendar:
    def __init__(self,available):
        self.available=dict(available)
        self.slots={}
        self.payments={}

    def book(self,who,start,end,site,price):
        entries=self.slots.setdefault(who,[])
        if (start>=end or any(lo<end and start<hi for lo,hi,_ in entries)
            or sum(hi-lo for lo,hi,_ in entries)+end-start>self.available[who]):
            return False
        entries.append((start,end,site))
        self.payments[who]=self.payments.get(who,0)+price
        return True


def schedule(room,events,opening):
    """Order by legal effect, independent of dispatch order."""
    free=opening
    frozen=spent=0
    rows=[]
    for at,who,kind,n in sorted(events):
        s=room.act(who,route('account',(kind,),track=str(at)),allowed=n<=free)
        if s.made:
            free-=n
            if kind=='freeze':
                frozen+=n
            else:
                spent+=n
        rows.append((at,who,s.made))
    require(opening==free+frozen+spent,'dated residual')
    return free,frozen,spent,rows


@dataclass(frozen=True)
class Arena:
    closure: int
    shelter: int
    enforcement: int
    reserve: int
    turnover: int

    def offer(self,room,who,t,peer,lag=0):
        epoch=(t*self.turnover)//4
        token=str(max(0,epoch-lag))
        windows=max(0,self.reserve+self.shelter-self.closure)
        signal=(1,2+self.turnover,1) if self.shelter else ()
        old=room.last.get(peer)
        u=route('hall',(token,'tap'),cues=(str(epoch),),ticks=windows+2,
                held=self.closure//2,rest=windows,intervals=signal)
        if old and room.book.project(old) and self.shelter:
            u=room.see(u,(old,))
        loss=max(0,self.enforcement*self.closure-self.shelter) if lag else 0
        return room.act(who,u,strain=(0,loss,loss))


class Register:
    """One identity has exactly one location even while its schedule is cold."""
    def __init__(self,limits):
        self.active={name:(minutes,[],[]) for name,minutes in limits.items()}
        self.cold={}
        self.moves=[]

    def reserve(self,who,start,end,site,fee):
        require(who in self.active,'not resident')
        maximum,slots,owed=self.active[who]
        if start>=end or end-start>maximum or any(
                a<end and start<b for a,b,_ in slots):
            return False
        slots.append((start,end,site))
        owed.append((end,fee))
        return True

    def leave(self,who):
        require(who in self.active and who not in self.cold,'duplicate exit')
        maximum,slots,owed=self.active.pop(who)
        self.cold[who]=(maximum,tuple(slots),tuple(owed))
        self.moves.append((who,-1))

    def enter(self,who):
        require(who in self.cold and who not in self.active,'duplicate entry')
        maximum,slots,owed=self.cold.pop(who)
        self.active[who]=(maximum,list(slots),list(owed))
        self.moves.append((who,1))
