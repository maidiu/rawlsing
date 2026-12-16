def _vocabulary(e):
    return dict(resources={r.key for r in e.material.resources},
                accounts={r.account for r in e.material.resources},
                practices={d.practice for d in e.material.domains},
                gates={g.premise.gate for g in e.gates},
                controllers={a for g in e.gates for a in g.premise.actors})


def source_dependencies(search):
    return (search,*(x for e in search.epochs for x in (e,e.material,*e.material.resources,
        *e.material.domains,*e.ledgers,*(y for g in e.gates for y in (g,g.premise,*g.decisions)))),
        *(x for a in search.adjacent for x in (a,*a.menus,*a.groups,*a.boundaries)))
