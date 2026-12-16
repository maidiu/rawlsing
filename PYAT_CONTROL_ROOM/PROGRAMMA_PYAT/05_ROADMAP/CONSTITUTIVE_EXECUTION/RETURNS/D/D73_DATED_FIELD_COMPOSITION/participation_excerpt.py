import z3 as z
from mastra.families import Held


def _check(solver,*args):
    result = solver.check(*args)
    if result==z.unknown:
        raise Held(solver.reason_unknown())
    return result


def _bind(study,field,model,basis,domains):
    if (not basis.frame or model.basis!=basis or field.scope!=model.scope or
            not model.source or not model.links or field.unknown):
        raise Held("unbound cohort or unresolved field")
    focus = tuple(a for a,_,_ in model.axes)
    study._roles(focus)
    if (not focus or set(focus)!={a for link in model.links for a in link.profile.axes}
            or any(a not in domains or study.refs[a]!=ref or study.meanings[a]!=r
                   for a,ref,r in model.axes)):
        raise Held("changed cohort interpretation")
    for link in model.links:
        axes = link.profile.axes
        if len(set(axes))!=len(axes) or any(len(c)!=len(axes) or
                any(v not in domains[k] for k,v in zip(axes,c)) for c in link.profile.cells):
            raise Held("unbound cohort profile")
    return focus


def _slots(field,model,focus,table):
    slots = {}
    for link in model.links:
        if (not link.source or not link.bearer or link.activity not in field.rules
                or link.bearer not in field.rules[link.activity].parties):
            raise Held("unbound activity participant")
        indexes = tuple(focus.index(k) for k in link.profile.axes)
        cells = {c for c in table if tuple(c[i] for i in indexes) in link.profile.cells}
        slots.setdefault(link.bearer,[]).append((link.activity,cells))
    return slots


def _assignment(material,choices,slots,x):
    # Exact assignments for one candidate schedule. No variable per
    # respondent, and no independent draw on each successive activity.
    placed = {r:{c:z.FreshBool("assigned") for c in x} for r in slots}
    for r,links in slots.items():
        row = placed[r]
        active = z.Or(*(choices[k] for k,_,_ in links))
        material.append(z.Sum([z.If(t,1,0) for t in row.values()])==z.If(active,1,0))
        for k,cells,assumption in links:
            material.append(z.Implies(z.And(choices[k],assumption),z.Or(*(row[c] for c in cells))))
    usage = {c:z.Sum([z.If(row[c],1,0) for row in placed.values()]) for c in x}
    return placed,usage
