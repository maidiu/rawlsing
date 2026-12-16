"""Forward formation abduction over incumbent C101R/MASTRA material fields.
All successors are modeled alternatives. No model proposal is a receipt or grant.
"""
from dataclasses import dataclass, replace
from collections import Counter
from itertools import product
from hashlib import sha256
import json

from C67_MATERIAL_DISCOVERY import DiscoveryHold

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)

def key(x):
    return sha256(canonical(x).encode()).hexdigest()

def require(ok, message):
    if not ok:
        raise DiscoveryHold(message)

def integer(x):
    return type(x) is int and x >= 0

def strings(x):
    return type(x) is list and all(type(v) is str and v for v in x) and len(set(x)) == len(x)

def exact(x, fields):
    require(type(x) is dict and set(x) == set(fields.split()), 'invalid proposal shape')

def amounts(x, vocabulary):
    require(type(x) is dict and set(x) <= set(vocabulary) and all(integer(v) for v in x.values()),
            'unbound resource/bearer or invalid units')
    return dict(x)

@dataclass(frozen=True)
class Episode:
    scope: tuple
    origins: tuple
    schedule: tuple
    unresolved: tuple
    attained: tuple
    burdens: tuple
    stock: tuple
    controllers: tuple
    # history is an explicit path of modeled possible activities, not an event ledger.
    history: tuple
    assumption_ids: tuple
    relations: tuple = ()

@dataclass(frozen=True)
class Proposal:
    parent_id: str
    packet: str
    # independent admission of a MODEL premise only, not a fact or native right
    warrant: str

def episode_id(e):
    from B125_SEMANTIC_ORIGINATION import digest
    return digest(e)

def _episode(field, chosen, origins, history, assumptions, claims, relations=()):
    chosen = tuple(sorted(chosen))
    balances = Counter(field.initial)
    burden, controllers = Counter(), set()
    for k in chosen:
        a = field.rules[k]
        balances.subtract(a.uses)
        balances.update(a.yields)
        burden.update(a.burdens)
        if k not in field.committed:
            controllers.update(a.veto)
    require(all(v >= 0 for v in balances.values()), 'owner returned negative closing stock')
    attained = tuple(sorted(k for k, paths in claims.items() if any(set(path) <= set(chosen) for path in paths)))
    return Episode(field.scope, origins, chosen, tuple(sorted(set(chosen) & field.unknown)),
                   attained, tuple(sorted(burden.items())), tuple(sorted(balances.items())),
                   tuple(sorted(controllers)), history + ((field.scope, chosen),), assumptions, relations)

def _claims(intent):
    return {c.key: c.alternatives for c in intent.claims}

def roots(intent, *, admitted, **limits):
    """Use C101R exhaustive schedules, never reselect a historical world."""
    from C101R_JOINT_DISTRIBUTION import read
    from C70_CONSTITUTIVE_RECIPIENT import _root_fields
    reading = read(intent, admitted=admitted, **limits)
    require(reading.state == 'COMPLETE_BOUNDED_JOINT_DISTRIBUTION', reading.state)
    kwargs = {k:v for k,v in limits.items() if k in ('history_limits','lineage_limits')}
    fields, _ = _root_fields(intent.terminal, admitted, kwargs)
    out = []
    for case in reading.cases:
        if case.withdrawn:
            continue  # forward histories use unwithdrawn base; counterfactuals remain in C101R
        matches = [f for f,_,_,o in fields if f.scope == case.scope and o == case.origins]
        require(len(matches) == 1, 'ambiguous field/origin identity')
        f = matches[0]
        for outcome in case.outcomes:
            for schedule in outcome.schedules:
                e = _episode(f,schedule,case.origins,(),(),_claims(intent))
                require(set(e.attained)==set(outcome.attained) and e.burdens==outcome.burdens
                        and e.unresolved==outcome.unresolved and e.controllers==outcome.controllers,
                        'C101R witness mismatch')
                out.append((e,f))
    return tuple(out)

def view(parent, field):
    """Plain model input; activity/resource identities and material consequences."""
    require(parent.scope == field.scope, 'changed parent field')
    return dict(parent=episode_id(parent), scope=field.scope, stock=dict(parent.stock),
                attained=parent.attained, unresolved=parent.unresolved,
                burdens=dict(parent.burdens), controllers=parent.controllers,
                prior_schedules=parent.history, relations=parent.relations,
                activities=[dict(key=a.key, at=a.at, parties=a.parties, veto=a.veto,
                                 uses=dict(a.uses), yields=dict(a.yields), requires=dict(a.requires),
                                 burdens=dict(a.burdens), admitted=a.admitted,
                                 exclusions=a.excludes, unknown=a.key in field.unknown)
                            for a in field.rules.values()])

def decode(raw):
    require(type(raw) is str and len(raw.encode()) <= 65536, 'bounded proposal JSON required')
    def unique(pairs):
        d=dict(pairs)
        require(len(d)==len(pairs), 'duplicate JSON key')
        return d
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda s: (_ for _ in ()).throw(DiscoveryHold(s)))

def propose(parent, field, proposer, *, cap=8):
    """Semantic callback supplies alternative complete edits, not executed authority."""
    packet=decode(proposer(view(parent,field)))
    require(type(packet) is list and 2 <= len(packet) <= cap, 'plural modeled alternatives required')
    result=tuple(Proposal(episode_id(parent),canonical(p),'') for p in packet)
    require(len(set(p.packet for p in result))==len(result), 'duplicate modeled alternative')
    return result

def compile_field(parent, field, proposal, *, admitted):
    """Create an incumbent Field from an explicit, independently admitted model edit.
    All predecessor activity identities must be continued or explicitly retired.
    New resources start at modeled zero; only activity output may fund them.
    """
    from mastra.field import Activity, Field
    require(type(proposal) is Proposal and proposal in admitted and proposal.warrant
            and proposal.parent_id==episode_id(parent) and parent.scope==field.scope,
            'unadmitted or stale formation proposal')
    p=decode(proposal.packet)
    exact(p,'account carry retire additions new_resources claims trigger relations')
    require(type(p['account']) is str and p['account'].strip() and len(p['account'])<=3000,
            'bounded explanatory account required')
    old=set(field.rules)
    carry,retire=p['carry'],p['retire']
    require(strings(carry) and strings(retire) and not set(carry)&set(retire)
            and set(carry)|set(retire)==old, 'incomplete activity continuity or retirement')
    t=p['trigger'];exact(t,'occurred missing stock_min')
    require(strings(t['occurred']) and strings(t['missing']) and
            not set(t['occurred'])&set(t['missing']) and set(t['occurred']+t['missing'])<=old,
            'unbound trigger')
    stock=dict(parent.stock)
    floors=amounts(t['stock_min'],stock)
    if not set(t['occurred'])<=set(parent.schedule) or set(t['missing'])&set(parent.schedule) or any(stock[k]<v for k,v in floors.items()):
        return None, {}, ()
    require(strings(p['new_resources']) and not set(p['new_resources'])&set(stock), 'new resource identity collision')
    stock.update({r:0 for r in p['new_resources']})
    actors={v for a in field.rules.values() for v in (*a.parties,*a.veto,*a.burdens)}
    start=max(a.at for a in field.rules.values())+1
    first=min(a.at for a in field.rules.values())
    activities=[]
    for k in carry:
        a=field.rules[k]
        require(set(a.excludes)<=set(carry), 'continuing exclusion needs explicit revision')
        activities.append(replace(a,at=start+a.at-first,
            admitted=None if k in field.unknown else a.admitted,
            admission_known_at=start, source='modeled continuation:'+proposal.parent_id,
            **{n:dict(getattr(a,n)) for n in ('uses','yields','requires','burdens')}))
    require(type(p['additions']) is list and len(p['additions'])<=32,'bounded additions')
    for a in p['additions']:
        exact(a,'key offset parties veto uses yields requires burdens excludes')
        require(type(a['key']) is str and a['key'] and integer(a['offset']) and a['offset']<=1000
                and strings(a['parties']) and a['parties'] and strings(a['veto'])
                and set(a['parties']+a['veto'])<=actors and strings(a['excludes']),
                'unbound new activity, bearer or controller')
        # No proposal can confer access: new channels are unresolved even when materially possible.
        activities.append(Activity(a['key'],start+a['offset'],tuple(a['parties']),
            'modeled alternative:'+key(p),uses=amounts(a['uses'],stock),
            yields=amounts(a['yields'],stock),requires=amounts(a['requires'],stock),
            burdens=amounts(a['burdens'],actors),veto=tuple(a['veto']),
            admitted=None,admission_known_at=start,excludes=tuple(a['excludes'])))
    names={a.key for a in activities}
    require(activities and len(names)==len(activities) and all(set(a.excludes)<=names for a in activities),
            'empty, duplicate or unbound successor menu')
    claims=p['claims']
    require(type(claims) is dict and claims and all(type(k) is str and k and type(paths) is list
            and all(strings(path) and path and set(path)<=names for path in paths)
            for k,paths in claims.items()), 'unbound reproductive claim')
    # Relations are not class labels: their effect is anchored in the specific
    # activities, controllers, resource flows or participation channels they name.
    relations=[]
    require(type(p['relations']) is list and len(p['relations'])<=32,'bounded relations')
    for rel in p['relations']:
        exact(rel,'key kind bearers controllers activities resources')
        require(type(rel['key']) is str and rel['key'] and rel['kind'] in
                ('employment','care','provision','association','symbolic','control')
                and all(strings(rel[k]) for k in ('bearers','controllers','activities','resources'))
                and rel['bearers'] and rel['activities'] and set(rel['activities'])<=names
                and set(rel['bearers']+rel['controllers'])<=actors
                and set(rel['resources'])<=set(stock), 'unbound relational constitution')
        acts=[a for a in activities if a.key in rel['activities']]
        require(set(rel['bearers'])<=set(v for a in acts for v in a.parties)
                and set(rel['controllers'])<=set(v for a in acts for v in a.veto)
                and set(rel['resources'])<=set(v for a in acts for m in (a.uses,a.yields,a.requires) for v in m),
                'relation has no matching operative activity, control or flow')
        relations.append((rel['key'],rel['kind'],tuple(rel['bearers']),tuple(rel['controllers']),
                          tuple(rel['activities']),tuple(rel['resources'])))
    require(len({r[0] for r in relations})==len(relations),'duplicate relation identity')
    if parent.relations:
        # Absence is not silent relational retirement: a successor must still
        # account for every prior relation, even if by an explicitly empty route.
        require({r[0] for r in parent.relations}<={r[0] for r in relations},
                'relation retirement/rupture needs a separate lineage decision')
    edition='modeled:'+key((proposal.parent_id,p))
    return Field(field.scope[0],edition,start,stock,tuple(activities)),claims,tuple(relations)

@dataclass(frozen=True)
class Advance:
    state: str
    episodes: tuple
    visited: int
    held: tuple = ()
    selected: None = None
    probability: None = None

def advance(parent, field, proposals, *, admitted, schedule_budget=4096):
    """Enumerate the actual owner feasibility surface; never silently truncate."""
    from mastra.families import Held
    require(integer(schedule_budget) and schedule_budget>0,'positive schedule budget')
    proposals=tuple(proposals)
    require(2<=len(proposals)<=8 and len({p.packet for p in proposals})==len(proposals),
            'plural distinct modeled alternatives required')
    result,held,visited=[],[],0
    for p in proposals:
        f,claims,relations=compile_field(parent,field,p,admitted=admitted)
        if f is None:
            held.append((key(p.packet),'TRIGGER_NOT_SATISFIED'));continue
        keys=tuple(f.rules)
        # Bounded exact enumeration, using the incumbent solver for each assignment.
        for bits in product((False,True),repeat=len(keys)):
            if visited>=schedule_budget:
                return Advance('UNSEARCHED_SCHEDULE_BUDGET',(),visited,tuple(held))
            visited+=1
            try:
                feasible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
            except Held:
                return Advance('UNSEARCHED_OWNER_HOLD',(),visited,tuple(held))
            if feasible:
                chosen=tuple(k for k,b in zip(keys,bits) if b)
                e=_episode(f,chosen,parent.origins,parent.history,parent.assumption_ids+(key(p.packet),),
                           claims,relations)
                result.append((e,f))
    require(all(p in admitted for p in proposals),'proposal admission revoked')
    return Advance('COMPLETE_BOUNDED_MODELED_SUCCESSORS',tuple(result),visited,tuple(held))

def recipient(study,finding,episode,field,request,*,proposal,admitted,slice_ref,prefix=(),withdrawn=()):
    """Use the actual retained recipient, with separate crosswalk admission.
    Do not export a contingent historical prefix as an established usable world.
    """
    from mastra.recipient import Situated, refine
    require(type(request) is Situated and request in admitted and proposal in admitted
            and proposal.warrant and key(proposal.packet) in episode.assumption_ids
            and episode.scope==field.scope==request.history_scope,
            'unadmitted or stale recipient correspondence')
    r=refine(study,finding,field,request,slice_ref=slice_ref,prefix=prefix,withdrawn=withdrawn)
    return dict(reading=r, history=episode.history, modeled_assumptions=episode.assumption_ids,
                grade='MODELED_ALTERNATIVE_ONLY', selected=None, probability=None,
                # Do not treat a proposed constitution as a source-issued or realized world.
                realized_world=None)

def challenge(study, compiled_scientific_rivals, **limits):
    """B126's actual retained empirical adjudication; no material inference from counts."""
    from B126_SEMANTIC_CONTINUATION import adjudicate
    return adjudicate(study, compiled_scientific_rivals, **limits)
