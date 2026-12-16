"""Bind independently qualified source profiles to generated situated roles.
A modeled bearer is not a survey respondent or selected real person.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C35_TARGET_FAMILY import Snapshot, capture
from C93_SITUATED_OPPORTUNITIES import basis
from C94_SITUATED_REPRODUCTION import Prepared as Courses, dependencies as course_dependencies, verify as verify_courses
from C75_PARTICIPATION_BRIDGE import ParticipationIntent


@dataclass(frozen=True)
class Condition:
    key: str
    template: str
    role: str
    first: int
    last: int
    bearers: tuple[str, ...] | None  # explicit all-matching modeled slots if None
    profile: object  # exact source-interpreted Event
    axes: tuple  # exact (axis, reference, reading) correspondence
    warrant: str  # independently warranted hypothetical participation prerequisite
    component: str | None = None  # exact mapped institutional role for a joined root


@dataclass(frozen=True)
class Search:
    courses: Courses
    snapshot: Snapshot
    conditions: tuple[Condition, ...]
    minimum: int
    offers: tuple[tuple[str, ...], ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    search: Search
    links: tuple
    link_budget: int
    state: str
    grade: str = 'DERIVED_SITUATED_PROFILE_CORRESPONDENCE__EXTERNAL_ADMISSION_REQUIRED'


def source_dependencies(s):return (s,s.snapshot,*course_dependencies(s.courses),*s.conditions)


def dependencies(p):return (p,*source_dependencies(p.search),*p.links)


def prepare(study,s,*,admitted,history_limits=None,lineage_limits=None,link_budget=4096):
    from mastra.families import Event
    from mastra.participation import Participation
    if (type(s) is not Search or s not in admitted or not s.warrant or type(s.courses) is not Courses
            or type(s.snapshot) is not Snapshot or capture(study)!=s.snapshot or not s.conditions
            or not _nat(link_budget) or not link_budget or any(x not in admitted for x in source_dependencies(s))
            or not _nat(s.minimum) or not 1<=s.minimum<=len(s.courses.claims)):
        raise DiscoveryHold('unadmitted situated scientific correspondence')
    p=s.courses;root=p.search.root
    from C74_INTERPENETRATION import JoinIntent
    verified_inventory=None
    if type(root) is JoinIntent and type(admitted) is tuple:
        from C94_SITUATED_REPRODUCTION import _verify_joined_inventory
        verified_inventory=_verify_joined_inventory(p,root,p.claims,admitted=admitted,
                            history_limits=history_limits,lineage_limits=lineage_limits)
    else:
        verify_courses(p,root,p.claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if p.absent:raise DiscoveryHold('absent bounded courses remain in C73; scientific demands cannot silently omit them')
    if type(root) is JoinIntent:
        if verified_inventory is None:
            from C99_INTERINSTITUTIONAL_REPRODUCTION import role_inventory
            templates,inventory=role_inventory(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        else:
            templates,inventory=verified_inventory
    else:
        local=basis(root);templates={(None,t.key):t for t in local.search.templates}
        inventory=tuple((None,a.template,a.tick,a.roles,o.key) for a,o in local.assignments)
    axes={a.name:a for a in s.snapshot.axes}
    if len({c.key for c in s.conditions})!=len(s.conditions):raise DiscoveryHold('duplicate situated profile condition')
    matches=[]
    for c in s.conditions:
        if (type(c) is not Condition or not c.key or not c.warrant or (c.component,c.template) not in templates
                or c.role not in templates[c.component,c.template].roles or type(c.first) is not int or type(c.last) is not int or c.first>c.last
                or (c.bearers is not None and (not c.bearers or len(set(c.bearers))!=len(c.bearers) or not all(c.bearers)))
                or type(c.profile) is not Event or not c.profile.axes or len(set(c.profile.axes))!=len(c.profile.axes)
                or not set(c.profile.axes)<=axes.keys()
                or c.axes!=tuple((k,axes[k].ref,axes[k].reading) for k in c.profile.axes)
                or any(len(row)!=len(c.profile.axes) or any(v not in axes[k].states for k,v in zip(c.profile.axes,row))
                       for row in c.profile.cells)):
            raise DiscoveryHold('unbound situated role/profile meaning')
        study._roles(c.profile.axes)
        rows=tuple((key,dict(roles)[c.role]) for component,template,tick,roles,key in inventory
                   if (component,template)==(c.component,c.template) and c.first<=tick<=c.last
                   and (c.bearers is None or dict(roles)[c.role] in c.bearers))
        if not rows or (c.bearers is not None and {b for _,b in rows}!=set(c.bearers)):
            raise DiscoveryHold('profile condition does not bind its complete modeled bearer scope')
        matches.append(rows)
    links=[]
    for c,rows in zip(s.conditions,matches):
        for activity,bearer in rows:
            if len(links)>=link_budget:return Prepared(s,(),link_budget,'UNSEARCHED')
            links.append(Participation(activity,bearer,c.profile,c.key+': '+c.warrant))
    if len(set(links))!=len(links):raise DiscoveryHold('duplicate derived participation relation')
    if any(not any(l.activity in path and l.bearer==claim.bearer for l in links)
           for claim in p.claims for path in claim.alternatives):
        raise DiscoveryHold('missing independently warranted claimant participation on derived course')
    if capture(study)!=s.snapshot or any(x not in admitted for x in source_dependencies(s)):
        raise DiscoveryHold('situated source meaning or admission changed')
    return Prepared(s,tuple(links),link_budget,'COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE')


def receive(study,p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE' or not warrant
            or any(x not in admitted for x in dependencies(p))
            or prepare(study,p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       link_budget=p.link_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated scientific derivation')
    s=p.search
    return ParticipationIntent(s.courses.search.root,s.snapshot,s.courses.claims,p.links,s.minimum,s.offers,s.withdrawals,warrant,p)


def verify(study,intent,*,admitted,history_limits=None,lineage_limits=None):
    p=intent.derivation
    if (type(p) is not Prepared or receive(study,p,admitted=admitted,warrant=intent.warrant,
            history_limits=history_limits,lineage_limits=lineage_limits)!=intent):
        raise DiscoveryHold('changed situated participation intent')
