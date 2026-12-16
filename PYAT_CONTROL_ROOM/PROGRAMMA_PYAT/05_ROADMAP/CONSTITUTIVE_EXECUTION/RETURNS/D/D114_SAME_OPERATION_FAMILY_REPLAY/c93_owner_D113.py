def _history_dependencies(h):
    if type(h) is Family:
        return (h,h.prepared,*source_dependencies(h.prepared.search),*candidate_dependencies(h.prepared),*h.formations)
    if type(h) is not Formation:raise DiscoveryHold('unbound situated historical support')
    i=h.intent
    return (h,i,*(x for e in i.epochs for x in (e,e.material,*e.material.resources,*e.material.domains,*e.ledgers,
            *(v for g in e.gates for v in (g,g.premise,*g.decisions)))),
            *(x for c in i.continuities for x in (c,*(g for k in ('resources','accounts','practices','gates','controllers') for g in getattr(c,k)))))


def _source_dependencies(s):
    return (s,*_history_dependencies(s.history),*s.templates,*s.windows,*s.menus,*s.constraints,*s.collisions,
            *(a for m in s.menus for a in m.candidates),*(f for t in s.templates for f in t.filings))


def dependencies(p):
    if type(p) is not Prepared:
        from C95_SITUATED_ACCESS_REVISION import Revision, dependencies as revision_dependencies
        if type(p) is Revision:return revision_dependencies(p)
        from C96_CONDITIONAL_REFORM import Prepared as Reform, dependencies as reform_dependencies
        if type(p) is Reform:return reform_dependencies(p)
        raise DiscoveryHold('unknown situated derivation')
    c=p.constitution
    return (p,*_source_dependencies(p.search),*((p.schedule,c,*c.gates,*c.filings,
            *(b.discovery for b in c.gates),c.material,*(o for _,o in p.assignments)) if c is not None else ()))


def basis(root):
    p=root.derivation
    if type(p) is Prepared:return p
    from C95_SITUATED_ACCESS_REVISION import Revision
    if type(p) is Revision:return p.after
    from C96_CONDITIONAL_REFORM import Prepared as Reform
    if type(p) is Reform:return basis(p.plan.root)
    raise DiscoveryHold('unknown situated opportunity basis')


def _terminal(s,admitted,history_limits,lineage_limits,*,replay=None):
    h=s.history
    if type(h) is Family:
        if h.state!='COMPATIBLE_LINEAGE_HISTORIES':
            raise DiscoveryHold('changed or incomplete historical lineage family')
        actual=receive_lineages(h.prepared,admitted=admitted,lineage_limits=lineage_limits,history_limits=history_limits)
        if actual!=h:raise DiscoveryHold('changed or incomplete historical lineage family')
        if replay is not None:replay.append(actual)
        fs=tuple(f for f in h.formations if f.state=='COMPATIBLE_BOUNDED_FORMATIONS')
    elif type(h) is Formation:
        if lineage_limits is not None:raise DiscoveryHold('lineage limits require plural lineage support')
        if h.state!='COMPATIBLE_BOUNDED_FORMATIONS' or discover_history(h.intent,admitted=admitted,**(history_limits or {}))!=h:
            raise DiscoveryHold('changed or incomplete historical formation')
        fs=(h,)
    else:raise DiscoveryHold('unbound situated historical support')
    if not fs or any(f.discoveries[-1]!=fs[0].discoveries[-1] for f in fs):
        raise DiscoveryHold('no common terminal discovery across historical support')
    return fs[0].discoveries[-1]
