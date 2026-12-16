def _identity(e):
    p=e.material
    resources=tuple(sorted((r.key,r.unit,r.account) for r in p.resources))
    domains=tuple(sorted((d.practice,d.resource,d.uses,d.yields) for d in p.domains))
    gates=tuple((g.premise.gate,g.premise.actors) for g in e.gates)
    return resources,domains,gates


def _vocabulary(e):
    return dict(resources={r.key for r in e.material.resources},
                accounts={r.account for r in e.material.resources},
                practices={d.practice for d in e.material.domains},
                gates={g.premise.gate for g in e.gates},
                controllers={a for g in e.gates for a in g.premise.actors})


def _lineages(groups, old, new, admitted, kind, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    left=set();right=set();mapping={};changes=[]
    for g in groups:
        if (type(g) is not Lineage or not contains(g) or not g.warrant
                or not (g.before or g.after) or len(set(g.before))!=len(g.before)
                or len(set(g.after))!=len(g.after) or not set(g.before)<=old or not set(g.after)<=new
                or left.intersection(g.before) or right.intersection(g.after)):
            raise DiscoveryHold('unadmitted, overlapping or unbound '+kind+' lineage')
        left.update(g.before);right.update(g.after)
        if len(g.before)==len(g.after)==1:mapping[g.before[0]]=g.after[0]
        else:changes.append((kind,g.before,g.after))
    if left!=old or right!=new:raise DiscoveryHold('incomplete '+kind+' lineage; no inferred retirement or birth')
    return mapping,changes


def _continuity(c, old, new, admitted, *, contains=None):
    if contains is None:contains=lambda x:x in admitted
    if (type(c) is not Continuity or not contains(c) or not c.warrant
            or (c.before,c.after)!=(old.tick,new.tick)):
        raise DiscoveryHold('unadmitted or mismatched historical continuity')
    ov,nv=_vocabulary(old),_vocabulary(new);maps={};changes=[]
    for kind in ov:
        maps[kind],delta=_lineages(getattr(c,kind),ov[kind],nv[kind],admitted,kind,contains=contains)
        changes.extend(delta)
    old_r={r.key:r for r in old.material.resources};new_r={r.key:r for r in new.material.resources}
    for a,b in maps['resources'].items():
        if old_r[a].unit!=new_r[b].unit:raise DiscoveryHold('continuing material resource changed unit without conversion')
        oa,na=old_r[a].account,new_r[b].account
        if maps['accounts'].get(oa)!=na:changes.append(('resource-account-association',(a,oa),(b,na)))
    og={g.premise.gate:g.premise for g in old.gates};ng={g.premise.gate:g.premise for g in new.gates}
    for a,b in maps['gates'].items():
        if {maps['controllers'].get(x) for x in og[a].actors}!=set(ng[b].actors):
            changes.append(('gate-controller-roster',(a,*og[a].actors),(b,*ng[b].actors)))
    return maps,TransitionShape(old.tick,new.tick,tuple(changes))


def _transport(state, maps, new):
    """Exact rename only for bijective, shape-conserving correspondence.
    No transfer of stock, entitlement, actual bearer or historical decision.
    """
    from C69_CONTROL_CONSTITUTION import GateRule
    recipes=tuple(sorted((replace(r,practice=maps['practices'][r.practice],resource=maps['resources'][r.resource])
                          for r in state.recipes),key=lambda r:(r.practice,r.resource)))
    by={maps['gates'][k]:v for k,v in state.rules};rules=[]
    for g in new.gates:
        p=g.premise;rule=by[p.gate];order={a:i for i,a in enumerate(p.actors)}
        coalitions=tuple(sorted((tuple(sorted((maps['controllers'][a] for a in c),key=order.get))
                                 for c in rule.coalitions),key=lambda c:sum(1<<order[a] for a in c)))
        rules.append((p.gate,GateRule(coalitions)))
    return State(recipes,tuple(rules))


def prior_identity(formation, k, kind, identity, available=()):
    """Resolve a comparable preceding relation from the admitted one-to-one
    lineage. A new/split/merged relation is not an old coefficient of zero.
    Call only after exact formation replay by the owning reader.
    """
    if not formation.intent.continuities:return identity,available
    c=formation.intent.continuities[k-1]
    def prior(groups,key):
        g=next((g for g in groups if key in g.after),None)
        if g is None or len(g.before)!=1 or len(g.after)!=1:
            raise DiscoveryHold('no comparable predecessor for emerged, split or merged relation')
        return g.before[0]
    if kind in ('uses','yields'):
        return (prior(c.practices,identity[0]),prior(c.resources,identity[1])),()
    gate=prior(c.gates,identity[0]);actors=tuple(prior(c.controllers,a) for a in available)
    old=next(g.premise for g in formation.intent.epochs[k-1].gates if g.premise.gate==gate)
    if not set(actors)<=set(old.actors):raise DiscoveryHold('no comparable preceding authorization availability')
    return (gate,),actors
