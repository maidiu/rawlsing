"""Evidence-directed communication over actual constitutive Horizon.
The admitted menu warrants optional availability of exact truthful notices,
not their actual delivery, an enacted policy, or a historical selection.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C78_CONSTITUTIVE_HORIZON import Inquiry, News, read


@dataclass(frozen=True)
class Menu:
    baseline: Inquiry
    offers: tuple[News, ...]
    warrant: str  # all submenus explicitly permitted as modeled inquiries


@dataclass(frozen=True)
class Boundary:
    menu: Menu
    sufficient: tuple  # (minimal offer keys, actual certified Horizon reading)
    insufficient: tuple  # (maximal offer keys, actual countergrade)
    unfinished: tuple | None
    tested: int
    state: str


def search(menu, *, admitted, inquiry_budget=128, root_limits=None,
           prefix_budget=128,strategy_budget=64,cut_budget=2048):
    from mastra.predict import monotone_boundary
    from mastra.families import Held
    if (type(menu) is not Menu or menu not in admitted or not menu.warrant
            or type(menu.baseline) is not Inquiry or menu.baseline not in admitted
            or not _nat(inquiry_budget) or not inquiry_budget
            or len({n.key for n in (*menu.baseline.notices,*menu.offers)})!=len(menu.baseline.notices)+len(menu.offers)
            or any(type(n) is not News or n not in admitted or not n.warrant for n in menu.offers)):
        raise DiscoveryHold('unadmitted or ambiguous optional communication menu')
    base=menu.baseline;offers=menu.offers;cache={}
    def evaluate(keys):
        if keys in cache:return cache[keys]
        if len(cache)>=inquiry_budget:return None
        # The independently admitted Menu authorizes this exact internal
        # projection of the inquiry. No new notice, record or fact admitted.
        q=replace(base,notices=(*base.notices,*(offers[k] for k in keys)))
        try:
            result=read(q,admitted=(*admitted,q),root_limits=root_limits,prefix_budget=prefix_budget,
                        strategy_budget=strategy_budget,cut_budget=cut_budget)
        except Held:
            return None
        cache[keys]=result
        return result
    def passes(r):
        # Horizon's exact guarantee is independent of enumeration of all
        # minimal controller coalitions. A full guarantee must still have a
        # certified witness for every queried withdrawal.
        n=len(base.claims)
        return all(p.security.guaranteed_same==n and bool(p.instructions) for _,p in r.prospects)
    good,bad,todo=monotone_boundary(tuple(range(len(offers))),evaluate,passes)
    # Any computed sufficient outcome must remain monotone over optional
    # availability. Check every actual observed comparison, not just the menu.
    if any(set(a)<=set(b) and passes(x) and not passes(y)
           for a,x in cache.items() for b,y in cache.items()):
        raise DiscoveryHold('nonmonotone optional communication court')
    if (menu not in admitted or base not in admitted or any(n not in admitted for n in offers)):
        raise DiscoveryHold('communication admission changed during inquiry')
    named=lambda ks:tuple(offers[k].key for k in ks)
    return Boundary(menu,tuple((named(k),v) for k,v in good),tuple((named(k),v) for k,v in bad),
                    None if todo is None else named(todo),len(cache),
                    'UNSEARCHED' if todo is not None else 'SUFFICIENT_PACKAGES' if good else 'NO_OFFERED_SUFFICIENT_PACKAGE')
