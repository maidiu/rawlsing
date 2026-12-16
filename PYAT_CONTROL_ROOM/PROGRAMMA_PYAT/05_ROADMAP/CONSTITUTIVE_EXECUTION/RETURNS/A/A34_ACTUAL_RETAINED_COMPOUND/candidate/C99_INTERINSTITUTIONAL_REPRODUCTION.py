"""Derive cross-institutional courses from actual C74 identity maps.
Each modeled need and cross-stage role relation requires independent warrant.
No same-spelling identity inference, duplicate shared act, actor or enacted course.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold,_nat,digest
from C73_RELATIONAL_POSITIONS import Claim
from C74_INTERPENETRATION import JoinIntent
from C70_CONSTITUTIVE_RECIPIENT import _root_fields,_terminal_dependencies
from C89_JOINT_HISTORY_DISCOVERY import relation_dependencies
from C93_SITUATED_OPPORTUNITIES import basis
from C94_SITUATED_REPRODUCTION import Continuity,Prepared


@dataclass(frozen=True)
class Stage:
    alternatives: tuple[tuple[str,str,str],...]  # component, template, claimant role
    first: int
    last: int
    warrant: str


@dataclass(frozen=True)
class Need:
    key: str
    bearer: str  # common mapped party identity, not a local name
    stages: tuple[Stage,...]
    continuity: tuple[Continuity,...]
    warrant: str


@dataclass(frozen=True)
class Search:
    root: JoinIntent
    needs: tuple[Need,...]
    warrant: str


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


def prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,course_budget=4096):
    if (type(s) is not Search or s not in admitted or not s.warrant or not s.needs or type(s.root) is not JoinIntent
            or not all(_nat(n) and n for n in (node_budget,course_budget))
            or any(x not in admitted for x in source_dependencies(s))):
        raise DiscoveryHold('unadmitted interinstitutional reproduction search')
    templates,inventory=role_inventory(s.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if len({n.key for n in s.needs})!=len(s.needs):raise DiscoveryHold('duplicate interinstitutional need')
    menus=[]
    for n in s.needs:
        if type(n) is not Need or not n.key or not n.bearer or not n.warrant or not n.stages:
            raise DiscoveryHold('invalid interinstitutional need')
        stage_menus=[]
        for st in n.stages:
            if (type(st) is not Stage or not st.warrant or type(st.first) is not int or type(st.last) is not int
                    or st.first>st.last or not st.alternatives or len(set(st.alternatives))!=len(st.alternatives)
                    or any((c,t) not in templates or r not in templates[c,t].roles for c,t,r in st.alternatives)):
                raise DiscoveryHold('unbound interinstitutional realization stage')
            stage_menus.append(tuple((tick,roles,key) for c,t,tick,roles,key in inventory if st.first<=tick<=st.last
                                and any((c,t)==(v,w) and dict(roles)[r]==n.bearer for v,w,r in st.alternatives)))
        if len(set(n.continuity))!=len(n.continuity) or any(type(c) is not Continuity or not c.warrant
                or not _nat(c.earlier) or not _nat(c.later) or not c.earlier<c.later<len(n.stages) or type(c.same) is not bool
                or any(c.earlier_role not in templates[v,t].roles for v,t,_ in n.stages[c.earlier].alternatives)
                or any(c.later_role not in templates[v,t].roles for v,t,_ in n.stages[c.later].alternatives)
                for c in n.continuity):raise DiscoveryHold('unbound interinstitutional bearer continuity')
        menus.append(stage_menus)
    rows=[];absent=[];visited=total=0;token=digest(s)
    def finish(state):
        return Prepared(s,tuple(rows) if state!='UNSEARCHED' else (),tuple(absent) if state!='UNSEARCHED' else (),
                        visited,node_budget,course_budget,state)
    for n,stage_menus in zip(s.needs,menus):
        paths=[];seen=set()
        for chosen in product(*stage_menus):
            if visited>=node_budget:return finish('UNSEARCHED')
            visited+=1
            if any(a[0]>=b[0] for a,b in zip(chosen,chosen[1:])):continue
            if any((dict(chosen[c.earlier][1])[c.earlier_role]==dict(chosen[c.later][1])[c.later_role])!=c.same
                   for c in n.continuity):continue
            path=tuple(a[2] for a in chosen)
            if path in seen:continue
            if total>=course_budget:return finish('UNSEARCHED')
            seen.add(path);paths.append(path);total+=1
        if not paths:absent.append(n.key)
        rows.append(Claim(n.key,n.bearer,tuple(paths),'derived independent interinstitutional course:'+token+':'+digest(n)))
    if any(x not in admitted for x in source_dependencies(s)):raise DiscoveryHold('interinstitutional need admission changed')
    return finish('COMPLETE_BOUNDED_REPRODUCTIVE_COURSES')
