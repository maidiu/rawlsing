def source_dependencies(s):
    if type(s) is not Search or type(s.root) is not JoinIntent:raise DiscoveryHold('unbound interinstitutional search')
    j=s.root
    return (s,j,*j.conjunctions,*relation_dependencies(j.historical_compatibility),
            *(x for c in j.components for x in (c,c.identities,*_terminal_dependencies(c.terminal))),
            *s.needs,*(x for n in s.needs for x in (*n.stages,*n.continuity)))


def role_inventory(root,*,admitted,history_limits=None,lineage_limits=None):
    """Replayed joined activity/role identities, shared by course and cohort discovery."""
    limits={k:v for k,v in (('history_limits',history_limits),('lineage_limits',lineage_limits)) if v is not None}
    cases,_=_root_fields(root,admitted,limits)
    if not cases:raise DiscoveryHold('empty interinstitutional field')
    templates={};inventory=[]
    for component in root.components:
        name=component.identities.component;local=basis(component.terminal)
        am=dict(component.identities.activities);pm=dict(component.identities.parties)
        templates.update({(name,t.key):t for t in local.search.templates})
        for a,o in local.assignments:
            roles=tuple((r,pm[v]) for r,v in a.roles);key=am[o.key]
            if any(key not in f.rules or f.rules[key].at!=a.tick or not {v for _,v in roles}<=set(f.rules[key].parties)
                   for f,_,_,_ in cases):raise DiscoveryHold('situated role differs from joined physical identity')
            inventory.append((name,a.template,a.tick,roles,key))
    return templates,tuple(inventory)
