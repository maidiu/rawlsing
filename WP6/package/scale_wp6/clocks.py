"""Three clocks. Public quantities are fixed point. The local book stays opaque."""
from hashlib import sha256
from astra_wp4 import Chronicle, Result, digest
from dunya_wp4.world import route
from dunya_wp4.ledger import Debt, Quantity, require
from dunya_wp5.settle import World
from cei_wp5.apparatus import Warrant, bind
from cei_wp5.offers import rosters

CASH='LOCAL_CURRENCY_MINOR'
UNITS=('KCAL','CARE_MIN')


class FieldClearingClock:
    def __init__(self, size):
        self.world=World('account')
        self.size=size
        self.budget=size
        self.cycle=0
        self.rolls=[]
        self.due=Debt(0,30,Quantity(CASH,100),10)
        self.available=0
        self.terms=rosters('q',[60,1],[90,1],[('first',[60,1]),('second',[60,1])])

    def open(self,day,paid):
        if (day-1)%30:
            return
        self.cycle+=1
        at=day-1
        guides=tuple(Warrant(x,'q','desk',at,at+29,'cover') for x in ('care','reserve'))
        ids,owners=bind(guides,at,('care','reserve'))
        due=self.due.due(30).amount if at else 0
        recognized=min(self.budget+paid,due)
        self.budget+=paid-recognized
        supply=max(t['required'] for t in self.terms['branches'] if t['guaranteed'])
        self.available=int(supply) if self.budget else 0
        event=self.world.issue('desk','clearing','renew'+str(day),
                dict(cash=self.budget,cover=self.available,arrears=due-recognized),
                ((str(ids['care']),CASH,recognized),))
        require(event.made and self.available<=90,'clearing')
        self.rolls.append((day,paid,due,recognized,self.budget,self.available,self.world.head))


class PeriodClock:
    def __init__(self):
        self.levels=(0,0)
        self.paid=0
        self.prior=b''
        self.jobs=0

    def terms(self,day,credit):
        # Delivered food and time cover determine the next rest opportunity.
        k,m=self.levels
        rest=2+int(k>=2000)+int(m>=30)
        return rest,1+int(credit and k<2000)

    def settle(self,claim,won,available,day):
        effort=claim.motion.effort
        made=bool(won and effort and claim.words)
        kc=2100 if made else 1800
        minutes=available if made else 0
        delta=tuple(zip(UNITS,self.levels,(kc,minutes)))
        self.levels=(kc,minutes)
        accepted=made and day%7!=0
        self.paid+=int(accepted)
        self.jobs+=int(made)
        loss=int(not made)
        return Result(made,(0,loss,loss),(),delta),int(accepted)


def face(day,room,rest,load,version):
    return route('r'+str(room)+'.'+str(day),('shift'+str(day),),cues=('v'+str(version),),
                 ticks=12,held=5,rest=rest,load=load,local=UNITS)


class BeatClock:
    """Each frozen offer is prepared in its own actor book before adjudication."""
    def __init__(self,origins):
        self.names=tuple(origins)
        self.n=len(self.names)
        require(self.n%2==0 and len(set(self.names))==self.n,'population')
        self.books=[Chronicle(origins={a:origins[a]},guard=False) for a in self.names]
        self.people=[PeriodClock() for _ in self.names]
        self.field=FieldClearingClock(self.n)
        self.paid=0
        self.work=0

    def step(self,day):
        field=self.field
        if (day-1)%30==0:
            field.open(day,self.paid)
            self.paid=0
        half=self.n//2
        # Each side pairs with a rotating counterpart. Neither ID sorts nor arrival grant priority.
        round_id=(day-1)//5
        pairs=[(i,half+(i+round_id)%half) for i in range(half)]
        claims=[]
        for j,(a,b) in enumerate(pairs):
            group=[]
            for slot,i in enumerate((a,b)):
                person=self.people[i]
                rest,load=person.terms(day,field.available)
                room=2*j+slot
                v=face(day,room,rest,load,field.cycle)
                group.append((i,room,rest,load,v,self.books[i].ask(self.names[i],v)))
            claims.append(group)
        rows=[]
        for j,group in enumerate(claims):
            # One scarce shared shift per contested pair. The two warrants rotate over time.
            scarce=(j+day)%5==0
            first=round_id%2
            remaining=1 if scarce else 2
            for slot in (first,1-first):
                i,room,rest,load,v,request=group[slot]
                person=self.people[i]
                y,credit=person.settle(request,remaining>0,field.available,day)
                receipt=self.books[i].commit(self.names[i],v,y,expected=request)
                require(receipt.motion==request.motion,'changed undertaking')
                remaining-=int(y.made)
                self.paid+=credit
                self.work+=request.motion.effort
                # Chain the complete local transition, including receipts for failed approaches.
                person.prior=sha256(person.prior+repr(receipt).encode()).digest()
                rows.append((i,room,rest,load,field.cycle,request.motion.effort,int(y.made),
                             credit,*person.levels,person.paid,person.prior.hex()))
            require(remaining>=0,'negative stock')
        return rows

    def summary(self):
        require(not any(book.fallbacks for book in self.books),'macro fallback')
        return dict(heads=digest([(a,p.prior.hex()) for a,p in zip(self.names,self.people)]),
                    allocations=sum(p.jobs for p in self.people),payments=sum(p.paid for p in self.people),
                    min_jobs=min(p.jobs for p in self.people),max_jobs=max(p.jobs for p in self.people),
                    work=self.work,fields=self.field.rolls,receipts=sum(len(b.stream) for b in self.books))


def deadline(opening,duration):
    return (opening.distance is not None and opening.rate is not None and
            opening.rate<0 and opening.distance>=0 and opening.distance+duration*opening.rate<=0)
