"""Forward formation abduction over incumbent C101R/MASTRA material fields.
All successors are modeled alternatives. No model proposal is a receipt or grant.
"""
from dataclasses import dataclass, replace
from collections import Counter
from itertools import product, combinations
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
    lineage: tuple = ()
    prior_unresolved: tuple = ()
    lifetime_burdens: tuple = ()
    claims: tuple = ()  # (need identity, bearer identity, acceptable activity courses)
    roster: tuple = ()  # bounded modeled bearer identities, including inactive bearers
    lifecycle: tuple = ()
    access_trace: tuple = ()  # scoped law and grade, not actual event evidence
    access_contingent: bool = False

@dataclass(frozen=True)
class Proposal:
    parent_id: str
    packet: str
    # independent admission of a MODEL premise only, not a fact or native right
    warrant: str

def episode_id(e):
    from B125_SEMANTIC_ORIGINATION import digest
    return digest(e)

def _episode(field, chosen, origins, history, assumptions, claims, relations=(), lineage=(), roster=None, lifecycle=(), access_trace=()):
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
    bound=tuple(sorted((k,b,tuple(tuple(p) for p in paths)) for k,(b,paths) in claims.items()))
    attained = tuple(k for k,b,paths in bound if any(set(path) <= set(chosen) for path in paths))
    unresolved=tuple(sorted(set(chosen) & field.unknown))
    if roster is None:
        roster={v for a in field.rules.values() for v in (*a.parties,*a.veto,*a.burdens)}|{b for k,b,p in bound}
    roster=tuple(sorted(roster))
    step=(field.scope,chosen,unresolved,tuple(sorted(burden.items())),tuple(sorted(balances.items())),relations,lineage,bound,attained,roster,lifecycle,access_trace)
    full=history+(step,)
    lifetime=Counter()
    for h in full:lifetime.update(dict(h[3]))
    prior=tuple((h[0],k) for h in full[:-1] for k in h[2])
    contingent=any(status.startswith('HYPOTHETICAL_') for h in full if h[11] for _,status in h[11][3])
    return Episode(field.scope, origins, chosen, unresolved, attained, step[3],step[4],
                   tuple(sorted(controllers)),full,assumptions,relations,lineage,prior,tuple(sorted(lifetime.items())),bound,roster,lifecycle,access_trace,contingent)

def _claims(intent):
    return {c.key: (c.bearer,c.alternatives) for c in intent.claims}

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

def view(parent, field, *, contradiction_budget=64):
    """Plain model input; activity/resource identities and material consequences."""
    require(parent.scope == field.scope, 'changed parent field')
    return dict(parent=episode_id(parent), scope=field.scope, stock=dict(parent.stock),
                attained=parent.attained, claims=parent.claims, unresolved=parent.unresolved,
                roster=parent.roster, lifecycle=[dict(kind=x.kind,identity=x.identity,triggers=x.triggers,account=x.account) for x in parent.lifecycle],
                access_trace=parent.access_trace,access_contingent=parent.access_contingent,
                burdens=dict(parent.burdens), controllers=parent.controllers,
                prior_schedules=[(*h[:10],tuple((x.kind,x.identity,x.triggers,x.account) for x in h[10]),h[11]) for h in parent.history], relations=parent.relations,
                prior_unresolved=parent.prior_unresolved,lifetime_burdens=dict(parent.lifetime_burdens),
                contradictions=contradictions(parent,field,budget=contradiction_budget),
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
    require(type(parent) is Episode and parent in admitted and type(proposal) is Proposal
            and proposal in admitted and proposal.warrant and proposal.parent_id==episode_id(parent)
            and parent.scope==field.scope and parent.history, 'unadmitted or stale formation proposal')
    require(set(parent.schedule)<=set(field.rules) and len(set(parent.schedule))==len(parent.schedule)
            and field._sat(*(v==(k in parent.schedule) for k,v in field.choices.items())),
            'parent schedule not feasible at owner')
    check=_episode(field,parent.schedule,parent.origins,parent.history[:-1],parent.assumption_ids,
                   {k:(b,p) for k,b,p in parent.claims},parent.relations,parent.lineage,parent.roster,parent.lifecycle,parent.access_trace)
    require(check==parent,'forged parent material or historical projection')
    p=decode(proposal.packet)
    exact(p,'account carry retire additions new_resources claims trigger relations lineage'+(' lifecycle' if 'lifecycle' in p else ''))
    require(type(p['account']) is str and p['account'].strip() and len(p['account'])<=3000,
            'bounded explanatory account required')
    old=set(field.rules)
    carry,retire=p['carry'],p['retire']
    require(strings(carry) and strings(retire) and not set(carry)&set(retire)
            and set(carry)|set(retire)==old, 'incomplete activity continuity or retirement')
    t=p['trigger'];exact(t,'occurred missing stock_min lifetime_burden_min repetitions needs_met needs_unmet relations_exercised')
    require(strings(t['occurred']) and strings(t['missing']) and
            not set(t['occurred'])&set(t['missing']) and set(t['occurred']+t['missing'])<=old,
            'unbound trigger')
    need_ids={k for k,b,paths in parent.claims}
    rel_ids={r[0] for r in parent.relations}
    require(strings(t['needs_met']) and strings(t['needs_unmet'])
            and not set(t['needs_met'])&set(t['needs_unmet'])
            and set(t['needs_met']+t['needs_unmet'])<=need_ids
            and strings(t['relations_exercised']) and set(t['relations_exercised'])<=rel_ids,
            'unbound or contradictory reproductive trigger')
    exercised={r[0] for r in parent.relations if set(r[4])<=set(parent.schedule)}
    from C120_FORMATION_LIFECYCLE import lifecycle,verify_needs
    life,roster,entrants,departures,emerged,retired,applies=lifecycle(parent,field,p)
    if not applies:return None, {}, (), ()
    stock=dict(parent.stock)
    floors=amounts(t['stock_min'],stock)
    burdens=dict(parent.lifetime_burdens)
    actors={v for a in field.rules.values() for v in (*a.parties,*a.veto,*a.burdens)}
    burden_floor=amounts(t['lifetime_burden_min'],actors|set(burdens))
    repetitions=amounts(t['repetitions'],{k for h in parent.history for k in h[1]}|old)
    counts=Counter(k for h in parent.history for k in h[1])
    if (not set(t['occurred'])<=set(parent.schedule) or set(t['missing'])&set(parent.schedule)
            or any(stock[k]<v for k,v in floors.items())
            or any(burdens.get(k,0)<v for k,v in burden_floor.items())
            or any(counts[k]<v for k,v in repetitions.items())
            or not set(t['needs_met'])<=set(parent.attained)
            or set(t['needs_unmet'])&set(parent.attained)
            or not set(t['relations_exercised'])<=exercised):
        return None, {}, (), ()
    require(strings(p['new_resources']) and not set(p['new_resources'])&set(stock), 'new resource identity collision')
    stock.update({r:0 for r in p['new_resources']})
    actors=roster
    start=max(a.at for a in field.rules.values())+1
    first=min(a.at for a in field.rules.values())
    activities=[]
    for k in carry:
        a=field.rules[k]
        require(set(a.excludes)<=set(carry), 'continuing exclusion needs explicit revision')
        require(not departures.intersection((*a.parties,*a.veto,*a.burdens)), 'departed bearer in continuing activity')
        activities.append(replace(a,at=start+a.at-first,
            admitted=None, # prior permission is not a grant for a new historical episode
            admission_known_at=start, source='modeled continuation:'+proposal.parent_id,
            **{n:dict(getattr(a,n)) for n in ('uses','yields','requires','burdens')}))
    require(type(p['additions']) is list and len(p['additions'])<=32,'bounded additions')
    for a in p['additions']:
        exact(a,'key offset parties veto uses yields requires burdens excludes')
        require(type(a['key']) is str and a['key'] and integer(a['offset']) and a['offset']<=1000
                and strings(a['parties']) and a['parties'] and strings(a['veto'])
                and set(a['parties']+a['veto'])<=actors and not set(a['veto'])&entrants and strings(a['excludes']),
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
    raw_claims=p['claims']
    require(type(raw_claims) is dict and (raw_claims or 'lifecycle' in p) and len(raw_claims)<=64,'bounded reproductive claims')
    claims={}; prior_claims={k:b for k,b,_ in parent.claims}
    by_name={a.key:a for a in activities}
    for k,c in raw_claims.items():
        exact(c,'bearer alternatives')
        b,paths=c['bearer'],c['alternatives']
        require(type(k) is str and k and type(b) is str and b in actors
                and (k not in prior_claims or b==prior_claims[k])
                and type(paths) is list and len(paths)<=64
                and all(strings(path) and path and set(path)<=names and
                        any(b in by_name[a].parties for a in path) for path in paths),
                'unbound reproductive need, bearer or acceptable course')
        claims[k]=(b,tuple(tuple(p) for p in paths))
    past_needs={k for h in parent.history for k,b,p in h[7]}
    require(not (set(claims)-set(prior_claims))&past_needs,'retired need identity cannot silently recur')
    if 'lifecycle' in p:
        verify_needs(parent,claims,emerged,retired,departures)
    else:
        require(set(prior_claims)<=set(claims),'unaccounted continuing need; preserve empty alternatives for no provision')
    relations=compile_relations(p['relations'],activities,actors,stock)
    lineage=compile_lineage(parent.relations,relations,p['lineage'])
    edition='modeled:'+key((proposal.parent_id,p))
    return Field(field.scope[0],edition,start,stock,tuple(activities)),claims,tuple(relations),lineage

def relation_kind(value):
    return (type(value) is str and 0<len(value)<=200
            and value==value.strip() and value.isprintable())

def compile_relations(raw, activities, actors, stock):
    """Compile open historical vocabulary to existing operative relations.

    A kind is a locally proposed semantic name, not an operation, class
    assignment or warrant. No name may substitute for bound practices,
    bearers, control channels or resource flows. The six earlier names
    retain exactly their tuple representation; no taxonomy is privileged.
    """
    names={a.key for a in activities}
    by_name={a.key:a for a in activities}
    relations=[]
    require(type(raw) is list and len(raw)<=32,'bounded relations')
    for rel in raw:
        exact(rel,'key kind bearers controllers activities resources')
        kind=rel['kind']
        require(type(rel['key']) is str and rel['key'] and relation_kind(kind)
                and all(strings(rel[k]) for k in ('bearers','controllers','activities','resources'))
                and rel['bearers'] and rel['activities'] and set(rel['activities'])<=names
                and set(rel['bearers']+rel['controllers'])<=actors
                and set(rel['resources'])<=set(stock), 'unbound relational constitution')
        acts=[by_name[a] for a in rel['activities']]
        require(set(rel['bearers'])<=set(v for a in acts for v in a.parties)
                and set(rel['controllers'])<=set(v for a in acts for v in a.veto)
                and set(rel['resources'])<=set(v for a in acts for m in (a.uses,a.yields,a.requires) for v in m),
                'relation has no matching operative activity, control or flow')
        relations.append((rel['key'],kind,tuple(rel['bearers']),tuple(rel['controllers']),
                          tuple(rel['activities']),tuple(rel['resources'])))
    require(len({r[0] for r in relations})==len(relations),'duplicate relation identity')
    return tuple(relations)

def compile_lineage(before,after,rows):
    """Exhaustive relation identity accounting; proposed changes are not actual history."""
    old,new={r[0] for r in before},{r[0] for r in after}
    seen_old,seen_new=set(),set()
    out=[]
    require(type(rows) is list and len(rows)<=64,'bounded explicit relation lineage')
    for row in rows:
        exact(row,'before after account')
        a,b=row['before'],row['after']
        require(strings(a) and strings(b) and (a or b) and set(a)<=old and set(b)<=new
                and not set(a)&seen_old and not set(b)&seen_new
                and type(row['account']) is str and row['account'].strip() and len(row['account'])<=1000,
                'unbound or overlapping relation lineage')
        seen_old.update(a);seen_new.update(b)
        shape=('EMERGENCE' if not a else 'DISSOLUTION' if not b else
               'SPLIT' if len(a)==1 and len(b)>1 else 'FUSION' if len(a)>1 and len(b)==1 else
               'CONTINUITY' if len(a)==len(b)==1 and a==b else 'REORGANIZATION')
        out.append((tuple(a),tuple(b),shape,row['account']))
    require(seen_old==old and seen_new==new,'unaccounted relation identity')
    return tuple(out)

def exposure(episode,field,*,withdrawn=(),route_budget=128):
    """Read structural and actually exercised relations separately.
    Exact incumbent options describe whole conjunctive activity channels;
    aggregate exposure does not constitute an empirical class assignment.
    """
    require(type(episode) is Episode and episode.scope==field.scope,'changed relation scope')
    result=[]
    for k,kind,bearers,controllers,activities,resources in episode.relations:
        options=field.options(activities,withdrawn=withdrawn,budget=route_budget)
        chosen=tuple(a for a in activities if a in episode.schedule)
        uses,yields=Counter(),Counter()
        actual_veto=set()
        for a in chosen:
            rule=field.rules[a];uses.update(rule.uses);yields.update(rule.yields)
            actual_veto.update(rule.veto)
        result.append(dict(relation=k,kind=kind,bearers=bearers,
             standing_controllers=controllers,exercised_controllers=tuple(sorted(actual_veto)),
             exercised_activities=chosen,whole_relation_exercised=set(chosen)==set(activities),
             gross=tuple((r,uses[r],yields[r]) for r in resources),
             options=options,unresolved=tuple(k for k in chosen if k in episode.unresolved)))
    return tuple(result)

def relation_inquiry(episode,field,*,max_order=3,query_budget=64,route_budget=128,
                     cut_budget=2048,withdrawn=(),forbidden=()):
    """Discover co-possibility of open named relations using the actual Field.

    Relation kinds are local names. The same physical activity is counted
    once in a conjunction. Complete infeasibility is not inferred from a
    partial/held search; a positive witness can survive an incomplete search.
    A distinct logical relation bundle is retained even when its physical
    demand is shared. Budgets charge logical inquiries, not cache misses.
    """
    from mastra.families import Held
    from itertools import combinations
    from copy import deepcopy
    require(type(episode) is Episode and episode.scope==field.scope,
            'changed relation inquiry scope')
    require(type(max_order) is int and 1<=max_order<=32 and
            all(type(n) is int and n>0 for n in (query_budget,route_budget,cut_budget)),
            'bounded relational inquiry')
    controllers={v for a in field.rules.values() for v in a.veto}
    require(type(withdrawn) is tuple and type(forbidden) is tuple and
            strings(list(withdrawn)) and strings(list(forbidden)) and
            set(withdrawn)<=controllers and set(forbidden)<=set(field.rules) and
            not set(forbidden)&set(field.committed),'unbound relation intervention')
    # Replay all relational anchors against the same current material field.
    raw=[dict(zip(('key','kind','bearers','controllers','activities','resources'),
                  (k,kind,list(b),list(c),list(a),list(r)))) for k,kind,b,c,a,r in episode.relations]
    actors={v for a in field.rules.values() for v in (*a.parties,*a.veto,*a.burdens)}|set(episode.roster)
    require(compile_relations(raw,tuple(field.rules.values()),actors,dict(episode.stock))==episode.relations,
            'changed modeled relation anchors')
    relations={r[0]:r for r in episode.relations};keys=tuple(sorted(relations))
    chosen=set(episode.schedule)
    require(chosen<=set(field.rules) and len(chosen)==len(episode.schedule),
            'unbound modeled schedule')
    rows=[];cache={};single={};visited=0;owner_calls=0;held=0
    from math import comb
    total=sum(comb(len(keys),n) for n in range(1,min(max_order,len(keys))+1))
    for n in range(1,min(max_order,len(keys))+1):
        for ids in combinations(keys,n):
            if visited>=query_budget:
                break
            visited+=1
            demand=tuple(sorted({a for k in ids for a in relations[k][4]}))
            if demand not in cache:
                owner_calls+=1
                try:
                    opt=field.options(demand,withdrawn=withdrawn,forbidden=forbidden,
                                      budget=route_budget,cut_budget=cut_budget)
                except Held:
                    value=dict(state='OWNER_HOLD',exhaustive=False,known=False,possible=False,
                               routes=(),veto_cuts=None)
                else:
                    require(opt.scope==field.scope,'changed relation option scope')
                    # Owner Options supports exact minimal histories. Canonicalize
                    # sets for JSON and preserve complete route/hold distinctions.
                    routes=tuple(dict(activities=tuple(sorted(r.activities)),
                        burdens=tuple(sorted(r.burdens.items())),vetoes=tuple(sorted(r.vetoes)),
                        unresolved=tuple(sorted(r.unresolved)),dependencies=r.dependencies) for r in opt.routes)
                    require(all(set(demand)<=set(r['activities']) for r in routes),
                            'relation route omits demanded activity')
                    known=any(not r['unresolved'] for r in routes)
                    possible=bool(routes)
                    value=dict(state=opt.state,exhaustive=opt.exhaustive,known=known,possible=possible,
                        routes=routes,veto_cuts=None if opt.cuts is None else
                        tuple(sorted(tuple(sorted(x)) for x in opt.cuts)))
                cache[demand]=value
            value=cache[demand]
            if value['state']=='OWNER_HOLD':held+=1
            if n==1:single[ids[0]]=value
            contradiction=bool(n>1 and value['state']=='BLOCKED_IN_MODEL' and value['exhaustive'] and
                               all(single[k]['possible'] for k in ids))
            shared=tuple(a for a in demand if sum(a in relations[k][4] for k in ids)>1)
            rows.append(dict(relations=ids,kinds=tuple(relations[k][1] for k in ids),
                activities=demand,shared_activities=shared,supplied_episode_exercises=set(demand)<=chosen,
                individually_possible_jointly_blocked=contradiction,options=deepcopy(value)))
        if visited>=query_budget:break
    return dict(scope=field.scope,grade='MODELED_RELATIONAL_CO_POSSIBILITY__NOT_OCCURRENCE_OR_AUTHORITY',
        max_order=max_order,within_order_total=total,visited=visited,unsearched=total-visited,
        higher_order_bundles_unsearched=sum(comb(len(keys),n) for n in range(max_order+1,len(keys)+1)),owner_calls=owner_calls,owner_holds=held,
        state='COMPLETE_BOUNDED_RELATION_INQUIRY' if visited==total and not held and
            all(r['options']['exhaustive'] for r in rows) else 'PARTIAL_OR_HELD_RELATION_INQUIRY',
        rows=tuple(rows),selected=None,probability=None)


def relation_prompt_context(episode,field,*,max_order=3,query_budget=64,
                            row_budget=24,route_preview=2):
    """Bounded semantic recruitment of actual relation-inquiry results.

    Prioritize genuine contradictions and shared practices, never convert an
    unsearched bundle to absence. Every omission is counted, and the full
    computed inquiry remains exactly identifiable. No external model call.
    """
    require(type(row_budget) is int and 1<=row_budget<=128 and
            type(route_preview) is int and 0<=route_preview<=8,
            'bounded relation context projection')
    report=relation_inquiry(episode,field,max_order=max_order,query_budget=query_budget)
    def priority(r):
        o=r['options']
        return (0 if r['individually_possible_jointly_blocked'] else
                1 if r['shared_activities'] else
                2 if o['state']=='OWNER_HOLD' or not o['exhaustive'] else
                3 if len(r['relations'])>1 else 4,
                len(r['relations']),r['relations'])
    rows=[]
    for r in sorted(report['rows'],key=priority)[:row_budget]:
        o=r['options'];routes=o['routes']
        summary=dict(state=o['state'],exhaustive=o['exhaustive'],known=o['known'],possible=o['possible'],
                     route_count=len(routes),routes_omitted=len(routes)-min(len(routes),route_preview),
                     routes=routes[:route_preview],
                     veto_cut_count=None if o['veto_cuts'] is None else len(o['veto_cuts']),
                     veto_cuts_omitted=None if o['veto_cuts'] is None else max(0,len(o['veto_cuts'])-route_preview),
                     veto_cuts=None if o['veto_cuts'] is None else o['veto_cuts'][:route_preview])
        rows.append(dict({k:v for k,v in r.items() if k!='options'},options=summary))
    return dict({k:v for k,v in report.items() if k!='rows'},
                inquiry_digest=key(report),row_budget=row_budget,route_preview=route_preview,
                rows=tuple(rows),rows_omitted=len(report['rows'])-len(rows),
                projection_grade='EXACT_BOUNDED_MODELED_CONTEXT__NOT_ACTUAL_HISTORY')


def need_positions(episode,field,*,withdrawn=(),route_budget=128):
    """Differentiated need attainment, dependency and joint feasible provision.

    Empty courses are unprovided modeled needs, never absent persons. Options
    retain whole-course competition and access uncertainty; no probabilities.
    """
    require(type(episode) is Episode and episode.scope==field.scope,'changed need scope')
    require(integer(route_budget) and route_budget>0,'positive route budget')
    rows=[];groups={}
    for k,b,paths in episode.claims:
        groups.setdefault(b,{})[k]=paths
        options=tuple(field.options(p,withdrawn=withdrawn,budget=route_budget) for p in paths)
        rows.append(dict(need=k,bearer=b,attained_in_episode=k in episode.attained,
                         courses=paths,options=options,unprovided=not paths))
    def capacity(d):
        live={k:p for k,p in d.items() if p}
        return field.capacity(live,withdrawn=withdrawn) if live else (0,0)
    all_needs={k:p for k,b,p in episode.claims}
    return dict(needs=tuple(rows),by_bearer=tuple((b,capacity(d),len(d)) for b,d in sorted(groups.items())),
                joint_capacity=capacity(all_needs),total_needs=len(all_needs),
                selected=None,probability=None,grade='MODELED_RELATIONAL_PROVISION')

def contradictions(episode,field,*,budget=64):
    """Bounded owner-derived material contradiction and leverage inquiry.
    No survey proxy, class assignment, causal history, or inferred collective action.
    Optimistic loss means even contingent routes fail after the modeled withdrawal.
    Conservative and optimistic capacities remain separate throughout.
    """
    from mastra.families import Held
    require(type(episode) is Episode and episode.scope==field.scope and integer(budget)
            and 1<=budget<=512,'unbound contradiction inquiry')
    claims={k:p for k,b,p in episode.claims if p}
    from mastra.field import Field
    control_rules={}
    for k,a in field.rules.items():
        if k not in field.committed:
            for v in a.veto:control_rules.setdefault(v,set()).add(k)
    controls=sorted(control_rules)
    # Same actual disabled activities imply the same incumbent capacity
    # problem. Distinct controller coalitions still have distinct receipts
    # and logical visits. Foreign Field implementations retain cold reads.
    shared={} if type(field) is Field else None
    visited=0;held=[];conflicts=[];cuts=[];already=set();cache={}
    def cap(keys,withdrawn=()):
        nonlocal visited
        ident=tuple(sorted(keys)),tuple(sorted(withdrawn))
        if ident in cache:return cache[ident]
        if visited>=budget:return None
        visited+=1
        physical=None
        if shared is not None:
            blocked=frozenset(k for v in withdrawn for k in control_rules[v])
            physical=(ident[0],blocked)
            if physical in shared:
                cache[ident]=shared[physical]
                return cache[ident]
        try:
            c=field.capacity({k:claims[k] for k in ident[0]},withdrawn=withdrawn) if keys else (0,0)
        except Held:
            held.append((ident,'OWNER_HOLD'));return None
        cache[ident]=c
        if physical is not None:shared[physical]=c
        return c
    baseline=cap(tuple(claims))
    # Only the optimistic upper bound may exclude simultaneous provision.
    # Every singleton is considered first; a held strict subset prevents a
    # stronger minimal-conflict assertion.
    singles={}
    for k in sorted(claims):
        singles[k]=cap((k,))
        if singles[k] is not None and singles[k][1]==0:
            conflicts.append((k,));already.add(frozenset((k,)))
    for n in range(2,min(3,len(claims))+1):
        for ks in combinations(sorted(claims),n):
            if visited>=budget:break
            if any(x<=set(ks) for x in already):continue
            subsets=tuple(combinations(ks,n-1))
            if not all((v:=cap(sub)) is not None and v[1]==len(sub) for sub in subsets):
                continue
            c=cap(ks)
            if c is not None and c[1] is not None and c[1]<n:
                conflicts.append(ks);already.add(frozenset(ks))
        if visited>=budget:break
    # Withdraw exact controllers jointly, not individual opportunity counts.
    # No assertion of actual collective organization follows.
    for n in range(1,min(2,len(controls))+1):
        for w in combinations(controls,n):
            if visited>=budget:break
            c=cap(tuple(claims),w)
            losses=[]
            for k in sorted(claims):
                if visited>=budget:break
                x=cap((k,),w)
                if x is not None and singles[k] is not None and singles[k][1]==1 and x[1]==0:
                    losses.append(k)
            cuts.append(dict(withdrawn=w,capacity=c,lost_possible_needs=tuple(losses),
                             assessed_needs=tuple(k for k in sorted(claims) if ((k,),w) in cache)))
        if visited>=budget:break
    return dict(grade='MODELED_BOUNDED_CONTRADICTIONS_NOT_HISTORICAL_FACT',
                baseline=baseline,unmet=tuple(k for k,b,p in episode.claims if k not in episode.attained),
                unprovided=tuple(k for k,b,p in episode.claims if not p),
                minimum_conflicts=tuple(conflicts),controller_withdrawals=tuple(cuts),
                visited=visited,budget=budget,owner_holds=tuple(held),
                max_conflict_size=3,max_withdrawal_size=2,exhaustive=False)

@dataclass(frozen=True)
class Advance:
    state: str
    episodes: tuple
    visited: int
    held: tuple = ()
    selected: None = None
    probability: None = None

def _visit_schedules(f,keys,visited,budget,emit):
    """Incumbent lexical Boolean leaves, with exact charged UNSAT blocks.

    Only a definitive owner UNSAT on a partial assignment excludes its
    completions. An unresolved partial query falls back to the ordinary
    leaf checks for that entire block. No new grants or solver mutations.
    """
    from mastra.families import Held
    n=len(keys);stack=[((),True)]
    while stack:
        bits,prune=stack.pop()
        if visited>=budget:return visited,'UNSEARCHED_SCHEDULE_BUDGET'
        remaining=n-len(bits)
        # Small residual blocks use the original leaf traversal; avoid
        # extra solver queries where prefix pruning cannot pay for itself.
        if prune and remaining>=4 and bits:
            try:possible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
            except Held:prune=False
            else:
                if not possible:
                    room=budget-visited
                    if remaining>=room.bit_length():return budget,'UNSEARCHED_SCHEDULE_BUDGET'
                    block=1<<remaining
                    visited+=block
                    continue
        if remaining:
            stack.append((bits+(True,),prune));stack.append((bits+(False,),prune))
            continue
        visited+=1
        try:feasible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
        except Held:return visited,'UNSEARCHED_OWNER_HOLD'
        if feasible:emit(tuple(k for k,b in zip(keys,bits) if b))
    return visited,None


def advance(parent, field, proposals, *, admitted, schedule_budget=4096):
    """Enumerate the actual owner feasibility surface; never silently truncate."""
    from mastra.families import Held
    require(integer(schedule_budget) and schedule_budget>0,'positive schedule budget')
    proposals=tuple(proposals)
    require(2<=len(proposals)<=8 and len({p.packet for p in proposals})==len(proposals),
            'plural distinct modeled alternatives required')
    result,held,visited=[],[],0
    for p in proposals:
        f,claims,relations,lineage=compile_field(parent,field,p,admitted=admitted)
        if f is None:
            held.append((key(p.packet),'TRIGGER_NOT_SATISFIED'));continue
        keys=tuple(f.rules)
        def emit(chosen):
            from C120_FORMATION_LIFECYCLE import lifecycle
            life,roster,_,_,_,_,_=lifecycle(parent,field,decode(p.packet))
            e=_episode(f,chosen,parent.origins,parent.history,parent.assumption_ids+(key(p.packet),),
                       claims,relations,lineage,roster,life)
            result.append((e,f))
        visited,state=_visit_schedules(f,keys,visited,schedule_budget,emit)
        if state is not None:return Advance(state,(),visited,tuple(held))
    require(parent in admitted and all(p in admitted for p in proposals),'proposal admission revoked')
    return Advance('COMPLETE_BOUNDED_MODELED_SUCCESSORS',tuple(result),visited,tuple(held))

def recipient(study,finding,episode,field,request,*,proposal,admitted,slice_ref,prefix=(),withdrawn=()):
    """Use the actual retained recipient, with separate crosswalk admission.
    Do not export a contingent historical prefix as an established usable world.
    """
    from mastra.recipient import Situated, refine
    require(type(episode) is Episode and episode in admitted and type(request) is Situated
            and request in admitted and proposal in admitted and proposal.warrant
            and episode.assumption_ids and key(proposal.packet)==episode.assumption_ids[-1]
            and episode.scope==field.scope==request.history_scope,
            'unadmitted or stale recipient correspondence')
    r=refine(study,finding,field,request,slice_ref=slice_ref,prefix=prefix,withdrawn=withdrawn)
    contingent=bool(episode.prior_unresolved or episode.unresolved or episode.access_contingent)
    return dict(reading=r, history=episode.history, modeled_assumptions=episode.assumption_ids,
                historical_access_contingent=contingent,
                usable_without_unresolved_history=False if contingent else r["usable_in_model"],
                grade='MODELED_ALTERNATIVE_ONLY', selected=None, probability=None,
                realized_world=None)

def challenge(study, compiled_scientific_rivals, **limits):
    """B126's actual retained empirical adjudication; no material inference from counts."""
    from B126_SEMANTIC_CONTINUATION import adjudicate
    return adjudicate(study, compiled_scientific_rivals, **limits)
