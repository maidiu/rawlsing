"""C123 — source-qualified gross material abduction in forward formations.

A recipe family constrains mapped practices jointly, not independent coefficients.
Admission of a correspondence is not a claim that a future practice occurs.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import Discovery, DiscoveryHold, discover, digest

@dataclass(frozen=True)
class ResourceMap:
    model: str
    source: str
    unit: str
    account: str
    warrant: str

@dataclass(frozen=True)
class PracticeMap:
    activity: str
    practice: str
    warrant: str

@dataclass(frozen=True)
class Plan:
    parent_id: str
    proposal_id: str
    scope: tuple
    discovery: Discovery
    resources: tuple[ResourceMap,...]
    practices: tuple[PracticeMap,...]
    warrant: str  # independent cross-regime applicability; not historical occurrence
    budget: int=100000
    alternative_budget: int=4096

@dataclass(frozen=True)
class Reading:
    plan: Plan
    state: str
    compatible: tuple
    rejected: tuple
    uncovered: tuple
    grade: str='MAPPED_GROSS_RECIPES__NOT_ACTUAL_HISTORY'
    selected: None=None
    probability: None=None

def require(ok,message):
    if not ok:raise DiscoveryHold(message)

def _replay(plan,admitted):
    require(type(plan) is Plan and plan in admitted and plan.warrant
            and type(plan.discovery) is Discovery and plan.discovery in admitted,
            'unadmitted material correspondence or discovery')
    q=plan.discovery
    fresh=discover(q.premise,q.evidence,admitted=admitted,budget=plan.budget,
                   alternative_budget=plan.alternative_budget)
    require(fresh==q,'changed or fabricated source recipe discovery')
    return fresh

def compare(plan,field,*,admitted):
    """Compare one exact future Field constitution against complete C67 rivals.

    Zero is interpreted only on explicit mapped cells of a complete source
    recipe. Unmapped activity/resource cells remain unqualified.
    """
    q=_replay(plan,admitted)
    require(field.scope==plan.scope,'changed modeled material field')
    rs={r.key:r for r in q.premise.resources}
    ps={x.practice for x in q.premise.domains}
    rm={};pm={}
    for m in plan.resources:
        require(type(m) is ResourceMap and m in admitted and m.warrant
                and m.model in field.initial and m.source in rs and m.model not in rm
                and m.source not in {v.source for v in rm.values()}
                and (m.unit,m.account)==(rs[m.source].unit,rs[m.source].account),
                'unbound, aliased or unit-inconsistent resource correspondence')
        rm[m.model]=m
    for m in plan.practices:
        require(type(m) is PracticeMap and m in admitted and m.warrant
                and m.activity in field.rules and m.practice in ps and m.activity not in pm,
                'unbound or duplicate practice correspondence')
        pm[m.activity]=m
    require(rm and pm,'empty material correspondence')
    # Repeated practices share ONE source coefficient pair across all occurrences.
    covered={(a,k) for a in pm for k in rm}
    nonzero={(a,k) for a,rule in field.rules.items()
             for k in set(rule.uses)|set(rule.yields)
             if rule.uses.get(k,0) or rule.yields.get(k,0)}
    uncovered=tuple(sorted(nonzero-covered))
    good=[];bad=[]
    for alt in q.alternatives:
        recipes={(x.practice,x.resource):(x.uses,x.yields) for x in alt}
        differences=[]
        for a,k in sorted(covered):
            rule=field.rules[a]
            actual=(rule.uses.get(k,0),rule.yields.get(k,0))
            expected=recipes[(pm[a].practice,rm[k].source)]
            if actual!=expected:differences.append((a,k,actual,expected))
        aid=digest(alt)
        if differences:bad.append((aid,tuple(differences)))
        else:good.append(aid)
    # A bounded witness survives incomplete discovery; failure to find a
    # witness in incomplete discovery is never contradiction.
    state=('UNSEARCHED_RECIPE_FAMILY' if q.state=='UNSEARCHED'
           else 'INCONSISTENT_SOURCE_PREMISE' if not q.alternatives
           else 'MAPPED_RECIPE_CONTRADICTED' if not good
           else 'PARTIALLY_MAPPED_RECIPE_COMPATIBLE' if uncovered
           else 'MAPPED_RECIPE_COMPATIBLE')
    require(plan in admitted and all(x in admitted for x in (*plan.resources,*plan.practices))
            and q in admitted and all(x in admitted for x in
              (q.premise,*q.premise.resources,*q.premise.domains,*q.evidence)),
            'material source admission revoked')
    return Reading(plan,state,tuple(good),tuple(bad),uncovered)

def read(parent,field,proposal,plan,*,admitted):
    from C115_BECOMING_FORMATIONS import compile_field,episode_id,key
    require(type(plan) is Plan and plan.parent_id==episode_id(parent)
            and plan.proposal_id==key(proposal.packet),'stale proposal material correspondence')
    base,_,_,_=compile_field(parent,field,proposal,admitted=admitted)
    if base is None:
        _replay(plan,admitted)
        return Reading(plan,'TRIGGER_NOT_SATISFIED',(),(),())
    return compare(plan,base,admitted=admitted)

def revisions(parent,field,proposal,plan,*,admitted):
    """Originate explicit revised model packets from whole C67 recipe rivals.

    This is a forward constructive operation, not auto-admission. Only explicitly
    authored additions may be amended; changing a carried recipe requires an
    explicit retirement/re-addition by the formation proposer.
    """
    from C115_BECOMING_FORMATIONS import Proposal,canonical,decode,episode_id,key
    result=read(parent,field,proposal,plan,admitted=admitted)
    if result.state in ('UNSEARCHED_RECIPE_FAMILY','INCONSISTENT_SOURCE_PREMISE',
                        'TRIGGER_NOT_SATISFIED'):
        return result,()
    packet=decode(proposal.packet)
    additions={a['key'] for a in packet['additions']}
    require({m.activity for m in plan.practices}<=additions,
            'recipe revision of carried activity requires explicit reconstitution')
    out=[];seen=set()
    for alt in plan.discovery.alternatives:
        p=decode(proposal.packet);rows={a['key']:a for a in p['additions']}
        recipe={(x.practice,x.resource):(x.uses,x.yields) for x in alt}
        for m in plan.practices:
            for n in plan.resources:
                u,y=recipe[m.practice,n.source]
                for side,value in (('uses',u),('yields',y)):
                    if value:rows[m.activity][side][n.model]=value
                    else:rows[m.activity][side].pop(n.model,None)
        raw=canonical(p)
        if raw in seen:continue
        seen.add(raw)
        out.append((digest(alt),Proposal(episode_id(parent),raw,'')))
    return result,tuple(out)
