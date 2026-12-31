"""Dated physical accounts. Debits and credits have a common dimension."""
from dataclasses import dataclass
from collections import Counter

SORTS = ('LOCAL_CURRENCY_MINOR','USD_CLEARING_CENTS','CARE_MIN','KCAL','WEAR_MILLI','UNIT')


def require(condition,reason):
    if not condition:
        raise ValueError(reason)


@dataclass(frozen=True)
class Quantity:
    sort: str
    amount: int

    def __post_init__(self):
        require(self.sort in SORTS and type(self.amount) is int,'dimension')

    def __add__(self,other):
        require(self.sort==other.sort,'conversion requires a process')
        return Quantity(self.sort,self.amount+other.amount)


@dataclass(frozen=True)
class Debt:
    origin: int
    maturity: int
    principal: Quantity
    basis_points: int

    def due(self,at):
        require(self.origin<=at and self.maturity>=self.origin and
                type(self.basis_points) is int and self.basis_points>=0,'dates')
        return self.principal+Quantity(self.principal.sort,
            self.principal.amount*self.basis_points*(at-self.origin)//10000)

    def shortfall(self,at,liquid):
        due=self.due(at)
        require(liquid.sort==due.sort,'settlement currency')
        return max(0,due.amount-liquid.amount) if at>=self.maturity else 0


class Ledger:
    def __init__(self,opening=()):
        self.balances=Counter()
        for name,unit,n in opening:
            require(Quantity(unit,n).amount>=0,'opening')
            self.balances[name,unit]+=n
        self.opening=self.balances.copy()
        self.journal=[]

    def can(self,legs):
        needed=Counter()
        for src,dst,unit,n in legs:
            require(Quantity(unit,n).amount>0 and src!=dst,'invalid leg')
            if unit in ('CARE_MIN','WEAR_MILLI'):
                require(src.split('.')[0]==dst.split('.')[0],'bearer substitution')
            needed[src,unit]+=n
        return all(self.balances[k]>=n for k,n in needed.items())

    def post(self,at,legs):
        require(self.can(legs),'overdraw')
        for src,dst,unit,n in legs:
            self.balances[src,unit]-=n
            self.balances[dst,unit]+=n
            self.journal.append((at,src,dst,unit,n))
        self.check()

    def check(self):
        rebuilt=self.opening.copy()
        for _,src,dst,unit,n in self.journal:
            rebuilt[src,unit]-=n
            rebuilt[dst,unit]+=n
        require(rebuilt==self.balances and min(rebuilt.values(),default=0)>=0,'residual')
        return tuple((u,sum(n for (a,k),n in rebuilt.items() if k==u)) for u in SORTS)


@dataclass(frozen=True)
class Lot:
    at: int
    beneficiary: str
    payer: str
    performer: str
    displaced: str
    holder: str
    predecessor: str

    def edges(self):
        route=(self.beneficiary,self.payer,self.performer,self.displaced,self.holder)
        return tuple(zip(route,route[1:]))


@dataclass
class Stock:
    capacity: int
    remaining: int
    flow: int
    clock: int = 0

    def take(self,at,n):
        require(all(type(x) is int and x>=0 for x in (at,n,self.flow,self.remaining))
                and at>=self.clock,'clock')
        new=min(self.capacity,self.remaining+(at-self.clock)*self.flow)
        require(n<=new,'exhausted')
        self.clock,self.remaining=at,new-n
        return self.remaining
