"""Discover bounded prospective practice opportunities from situated role menus.
No actor allocation, actual occurrence, inferred access or new material solver.
"""
from dataclasses import dataclass, replace
from itertools import product, combinations
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat, digest, Opportunity, Schedule
from C69_CONTROL_CONSTITUTION import Constitution, GateBinding, Filing, FilingMenu
from C72_HISTORICAL_FORMATION import Formation, discover_history
from C86_LINEAGE_DISCOVERY import Family, receive as receive_lineages, source_dependencies, candidate_dependencies
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent


@dataclass(frozen=True)
class Template:
    key: str
    practice: str
    roles: tuple[str, ...]
    distinct: tuple[tuple[str,str], ...]
    veto_roles: tuple[str, ...]
    requires: tuple[tuple[str,int], ...]
    burdens: tuple[tuple[str,int], ...]  # role burden, accumulated for one bearer
    gate: str | None
    office: str | None
    filings: tuple[Filing, ...]  # explicit complete modeled filing channel menu
    warrant: str


@dataclass(frozen=True)
class Window:
    template: str
    tick: int
    grant_tick: int | None
    exclusive: bool  # at most one assignment realizes this same physical opportunity
    warrant: str


@dataclass(frozen=True)
class Access:
    bearer: str
    available: bool | None  # unknown is retained, not a favorable assumption
    receipt: str
    warrant: str


@dataclass(frozen=True)
class RoleMenu:
    template: str
    tick: int
    role: str
    candidates: tuple[Access, ...]
    warrant: str  # complete bounded candidate inventory, not population coverage


@dataclass(frozen=True)
class Constraint:
    template: str
    tick: int
    roles: tuple[str, ...]
    allowed: tuple[tuple[str, ...], ...]
    warrant: str  # independent joint modeled role compatibility


@dataclass(frozen=True)
class Collision:
    key: str
    roles: tuple[tuple[str,str], ...]  # same bearer at same tick cannot realize both roles
    warrant: str


@dataclass(frozen=True)
class Search:
    history: Formation | Family
    edition: str
    stocks: tuple[tuple[str,int], ...]
    templates: tuple[Template, ...]
    windows: tuple[Window, ...]
    menus: tuple[RoleMenu, ...]
    constraints: tuple[Constraint, ...]
    collisions: tuple[Collision, ...]
    warrant: str


@dataclass(frozen=True)
class Assignment:
    template: str
    tick: int
    roles: tuple[tuple[str,str], ...]


@dataclass(frozen=True)
class Prepared:
    search: Search
    assignments: tuple[tuple[Assignment,Opportunity], ...]
    schedule: Schedule | None
    constitution: Constitution | None
    visited: int
    collision_checks: int
    node_budget: int
    opportunity_budget: int
    collision_budget: int
    state: str
    grade: str = 'DERIVED_SITUATED_OPPORTUNITIES__EXTERNAL_ADMISSION_REQUIRED'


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


def _role_rows(roles, menus, distinct, constraints, visited, node_budget):
    """Yield qualified role assignments in product order with exact leaf charges.

    Prefix projections are derived from each explicit allowed relation, not
    from an assumed joint relation. Full rows still satisfy every constraint.
    A final sentinel returns the incumbent logical count and cutoff state.
    """
    if any(not menu for menu in menus):
        yield None,visited,False;return
    canonical=(all(type(r) is str for r in roles) and
               all(type(a.bearer) is str for menu in menus for a in menu) and
               all(type(v) is str for c in constraints for row in c.allowed for v in row))
    # Preserve the equality-only incumbent path for noncanonical inputs.
    if not canonical or not roles:
        for chosen in product(*menus):
            if visited>=node_budget:
                yield None,visited,True;return
            visited+=1;values=dict(zip(roles,(a.bearer for a in chosen)))
            if any(values[a]==values[b] for a,b in distinct) or any(tuple(values[r] for r in c.roles) not in c.allowed for c in constraints):continue
            yield chosen,visited,False
        yield None,visited,False;return
    n=len(roles);positions={r:i for i,r in enumerate(roles)}
    conflicts=[[] for _ in roles];relations=[[] for _ in roles]
    for a,b in distinct:
        i,j=sorted((positions[a],positions[b]));conflicts[j].append(i)
    for c in constraints:
        order=sorted((positions[r],j) for j,r in enumerate(c.roles))
        for k,(depth,_) in enumerate(order,1):
            indices=tuple(i for i,_ in order[:k])
            projection={tuple(row[j] for _,j in order[:k]) for row in c.allowed}
            relations[depth].append((indices,projection))
    suffix=[1]*(n+1)
    for i in range(n-1,-1,-1):suffix[i]=min(node_budget+1,len(menus[i])*suffix[i+1])
    cursor=[0]*n;chosen=[None]*n;values=[None]*n;depth=0
    while depth>=0:
        if cursor[depth]>=len(menus[depth]):
            cursor[depth]=0;depth-=1
            if depth>=0:cursor[depth]+=1
            continue
        if visited>=node_budget:
            yield None,visited,True;return
        a=menus[depth][cursor[depth]];chosen[depth]=a;values[depth]=a.bearer
        if (any(values[i]==a.bearer for i in conflicts[depth]) or
                any(tuple(values[i] for i in ix) not in allowed for ix,allowed in relations[depth])):
            block=suffix[depth+1]
            if block>node_budget-visited:
                yield None,node_budget,True;return
            visited+=block;cursor[depth]+=1;continue
        if depth+1<n:
            depth+=1;continue
        visited+=1
        yield tuple(chosen),visited,False
        cursor[depth]+=1
    yield None,visited,False


def prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,opportunity_budget=4096,collision_budget=1000000):
    return _prepare(s,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                    node_budget=node_budget,opportunity_budget=opportunity_budget,collision_budget=collision_budget)


def _prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,opportunity_budget=4096,collision_budget=1000000,replay=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(s) is not Search or s not in admitted or not s.edition or not s.warrant or not s.templates or not s.windows
            or not all(_nat(n) and n for n in (node_budget,opportunity_budget,collision_budget))
            or any(not contains(x) for x in _source_dependencies(s))):
        raise DiscoveryHold('unadmitted situated opportunity search or invalid limits')
    m,gs=_terminal(s,admitted,history_limits,lineage_limits,replay=replay);p=m.premise
    if len(dict(s.stocks))!=len(s.stocks) or set(dict(s.stocks))!={r.key for r in p.resources} or not all(_nat(v) for _,v in s.stocks):
        raise DiscoveryHold('unbound prospective opening stocks')
    templates={t.key:t for t in s.templates};gates={g.premise.gate:g for g in gs};resources=set(dict(s.stocks))
    if len(templates)!=len(s.templates):raise DiscoveryHold('duplicate practice template')
    for t in s.templates:
        if (type(t) is not Template or not t.key or not t.warrant or t.practice not in {d.practice for d in p.domains}
                or not t.roles or not all(t.roles) or len(set(t.roles))!=len(t.roles)
                or len(set(t.veto_roles))!=len(t.veto_roles) or not set(t.veto_roles)<=set(t.roles)
                or any(len(pair)!=2 or pair[0]==pair[1] or not set(pair)<=set(t.roles) for pair in t.distinct)
                or any(len(dict(v))!=len(v) or not all(_nat(n) for _,n in v) for v in (t.requires,t.burdens))
                or not set(dict(t.requires))<=resources or not set(dict(t.burdens))<=set(t.roles)):
            raise DiscoveryHold('invalid situated practice template')
        if t.gate is None:
            if t.office is not None or t.filings:raise DiscoveryHold('unbound filing template')
        elif t.gate not in gates or not t.office:raise DiscoveryHold('unknown terminal authorization relation')
        else:
            keys={f.key for f in t.filings}
            if len(keys)!=len(t.filings) or any(type(f) is not Filing or not f.key or not f.warrant
                    or len(set(f.coalition))!=len(f.coalition) or not set(f.coalition)<=set(gates[t.gate].premise.actors)
                    or any(len(dict(v))!=len(v) or any(not k or not _nat(n) for k,n in v) for v in (f.uses,f.requires,f.burdens))
                    or not (set(dict(f.uses))|set(dict(f.requires)))<=resources or not set(f.excludes)<=keys or f.key in f.excludes
                    for f in t.filings):raise DiscoveryHold('invalid bounded filing template')
    windows={(w.template,w.tick):w for w in s.windows}
    if len(windows)!=len(s.windows) or set(t.key for t in s.templates)!={w.template for w in s.windows}:
        raise DiscoveryHold('duplicate or missing bounded practice window')
    for w in s.windows:
        if (type(w) is not Window or not w.warrant or w.template not in templates or type(w.tick) is not int or w.tick<=p.as_of
                or type(w.exclusive) is not bool):raise DiscoveryHold('invalid prospective practice window')
        t=templates[w.template]
        if ((t.gate is None and w.grant_tick is not None) or (t.gate is not None and
                (type(w.grant_tick) is not int or not p.as_of<w.grant_tick<w.tick))):raise DiscoveryHold('unbound prospective grant date')
    menus={(a.template,a.tick,a.role):a for a in s.menus}
    expected={(w.template,w.tick,r) for w in s.windows for r in templates[w.template].roles}
    if len(menus)!=len(s.menus) or set(menus)!=expected:raise DiscoveryHold('incomplete situated role menu; no inferred absence')
    for a in s.menus:
        if (type(a) is not RoleMenu or not a.warrant or len({b.bearer for b in a.candidates})!=len(a.candidates)
                or any(type(b) is not Access or not b.bearer or not b.receipt or not b.warrant
                       or (b.available is not None and type(b.available) is not bool) for b in a.candidates)):
            raise DiscoveryHold('invalid or ambiguous modeled access inventory')
    constraints={k:[] for k in windows}
    for c in s.constraints:
        k=(c.template,c.tick)
        if (type(c) is not Constraint or not c.warrant or k not in windows or not c.roles or len(set(c.roles))!=len(c.roles)
                or not set(c.roles)<=set(templates[c.template].roles) or len(set(c.allowed))!=len(c.allowed)
                or any(len(row)!=len(c.roles) or any(v not in {a.bearer for a in menus[(*k,r)].candidates}
                    for v,r in zip(row,c.roles)) for row in c.allowed)):
            raise DiscoveryHold('unbound situated joint role constraint')
        constraints[k].append(c)
    if (len({c.key for c in s.collisions})!=len(s.collisions) or any(type(c) is not Collision or not c.key or not c.warrant
            or not c.roles or len(set(c.roles))!=len(c.roles) or any(t not in templates or r not in templates[t].roles for t,r in c.roles)
            for c in s.collisions)):raise DiscoveryHold('unbound role collision relation')
    from C67_MATERIAL_DISCOVERY import _LocalDigest
    local_digest=_LocalDigest()
    rows=[];visited=checks=0;token=local_digest(s)
    def finish(state,schedule=None,constitution=None):
        return Prepared(s,tuple(rows) if state=='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' else (),schedule,constitution,visited,checks,
                        node_budget,opportunity_budget,collision_budget,state)
    for w in s.windows:
        t=templates[w.template];k=(w.template,w.tick)
        role_menus=tuple(menus[(*k,r)].candidates for r in t.roles)
        for chosen,visited,held in _role_rows(t.roles,role_menus,t.distinct,constraints[k],visited,node_budget):
            if held:return finish('UNSEARCHED')
            if chosen is None:break
            roles=dict(zip(t.roles,(a.bearer for a in chosen)))
            if len(rows)>=opportunity_budget:return finish('UNSEARCHED')
            assignment=Assignment(t.key,w.tick,tuple(roles.items()));key='@C93:'+local_digest(assignment)
            admitted_state=False if any(a.available is False for a in chosen) else None if any(a.available is None for a in chosen) else True
            burdens={}
            for r,v in t.burdens:burdens[roles[r]]=burdens.get(roles[r],0)+v
            o=Opportunity(key,t.practice,w.tick,tuple(dict.fromkeys(roles.values())),tuple(dict.fromkeys(roles[r] for r in t.veto_roles)),
                          token+':'+local_digest(assignment),admitted_state,(),t.requires,tuple(sorted(burdens.items())))
            rows.append((assignment,o))
    if not rows:return finish('NO_BOUNDED_SITUATED_OPPORTUNITIES')
    # Keep the original attempted-pair budget and exact sorted exclusions.
    # For canonical role identities, construct only the pairs sharing a
    # physical window or a collision-rule/bearer/tick group. A cutoff never
    # exposes partial rows, so charging the original total is sufficient.
    canonical=(len({o.key for _,o in rows})==len(rows)
               and all(type(a.template) is str and all(type(r) is str and type(b) is str
                       for r,b in a.roles) for a,_ in rows)
               and all(type(t) is str and type(r) is str for c in s.collisions for t,r in c.roles))
    if canonical:
        total=len(rows)*(len(rows)-1)//2
        checks=min(total,collision_budget)
        if total>collision_budget:return finish('UNSEARCHED')
        excluded={o.key:set() for _,o in rows}
        groups={}; role_groups={}
        for ci,c in enumerate(s.collisions):
            for tr in c.roles:role_groups.setdefault(tr,[]).append(ci)
        for a,o in rows:
            if windows[(a.template,a.tick)].exclusive:
                groups.setdefault(('window',a.template,a.tick),[]).append(o.key)
            memberships={(ci,bearer) for role,bearer in a.roles
                         for ci in role_groups.get((a.template,role),())}
            for ci,bearer in memberships:
                groups.setdefault(('collision',ci,bearer,a.tick),[]).append(o.key)
        for members in groups.values():
            for a,b in combinations(members,2):
                excluded[a].add(b);excluded[b].add(a)
    else:
        excluded={o.key:[] for _,o in rows}
        for (a,o),(b,v) in combinations(rows,2):
            if checks>=collision_budget:return finish('UNSEARCHED')
            checks+=1
            if a.tick!=b.tick:continue
            same_window=a.template==b.template and windows[(a.template,a.tick)].exclusive
            collision=any({bearer for role,bearer in a.roles if (a.template,role) in c.roles}&
                          {bearer for role,bearer in b.roles if (b.template,role) in c.roles} for c in s.collisions)
            if same_window or collision:excluded[o.key].append(v.key);excluded[v.key].append(o.key)
    rows=[(a,replace(o,excludes=tuple(sorted(excluded[o.key])))) for a,o in rows]
    bindings=[];filings=[]
    for a,o in rows:
        t=templates[a.template];w=windows[(a.template,a.tick)]
        if t.gate is not None:
            # Gate/channel identity follows the unchanged practice, date and
            # assignment, not the mutable access evidence receipt. Complete
            # current source remains bound in the opportunity and schedule.
            anchor=':'.join((p.site,p.regime,s.edition,local_digest(t),local_digest(w),local_digest(a)))
            b=GateBinding(gates[t.gate],o.key,w.grant_tick,t.office,'derived independently warranted situated gate: '+anchor)
            bindings.append(b);filings.append(FilingMenu(b,t.filings,'derived complete modeled filing menu: '+anchor))
    if not bindings:return finish('NO_BOUNDED_GATED_CONSTITUTION')
    schedule=Schedule(p,s.edition,s.stocks,tuple(o for _,o in rows),'derived situated schedule: '+token)
    constitution=Constitution(m,schedule,tuple(bindings),'derived bounded situated constitution: '+token,tuple(filings))
    if any(not contains(x) for x in _source_dependencies(s)):raise DiscoveryHold('situated source admission changed')
    return finish('COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES',schedule,constitution)


def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    return _receive(p,admitted=admitted,warrant=warrant,history_limits=history_limits,lineage_limits=lineage_limits)


def _receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None,replay=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    reader=prepare if replay is None else lambda *a,**kw:_prepare(*a,**kw,replay=replay)
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' or not warrant
            or any(not contains(x) for x in dependencies(p)) or reader(p.search,admitted=admitted,
                history_limits=history_limits,lineage_limits=lineage_limits,node_budget=p.node_budget,
                opportunity_budget=p.opportunity_budget,collision_budget=p.collision_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated opportunity derivation')
    h=p.search.history
    return LineageTerminalIntent(h,p.constitution,warrant,p) if type(h) is Family else TerminalIntent(h,p.constitution,warrant,p)


def verify(root,*,admitted,history_limits=None,lineage_limits=None):
    p=root.derivation
    if type(p) is not Prepared:
        from C96_CONDITIONAL_REFORM import Prepared as Reform, verify as verify_reform
        if type(p) is Reform:return verify_reform(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        from C95_SITUATED_ACCESS_REVISION import verify as verify_revision
        return verify_revision(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if (receive(p,admitted=admitted,warrant=root.warrant,
                history_limits=history_limits,lineage_limits=lineage_limits)!=root):
        raise DiscoveryHold('changed situated terminal root')


# Exact A112 ordinary record classes which cannot be queried by this
# C93/C73 historical verification path. Their scientific descendants are
# not admitted or reused by the material family reader.
_FAMILY_NONOPERANDS = {
    'C35_TARGET_FAMILY': ('Axis','Map','Snapshot','Clock','Source','Premise'),
    'C73_RELATIONAL_POSITIONS': ('PositionIntent','Circulation','Position','CoalitionRead','Case','Reading'),
    'C75_PARTICIPATION_BRIDGE': ('ParticipationIntent','Prepared','CaseRead','Reading','_TerminalCase'),
    'C80_COMMON_COHORT_CONTRAST': ('Query','Comparison','LawWitness','Contrast','Reading','AcquisitionOffer','AcquisitionReceipt'),
    'C97_SITUATED_PARTICIPATION': ('Condition','Search','Prepared'),
    'C98_SITUATED_RETAINED_FAMILY': ('Search','Prepared','Bound','Entrance','Reading'),
    'C102_COHORT_DISTRIBUTION': ('Request','LawSupport','Reading'),
    'C103_CONDITIONAL_COHORT': ('Request','Reading'),
    'C104_JOINT_INQUIRY': ('Question','Inquiry','Receipt','World','Result'),
    'C105_CORRELATED_ACCESS': ('Relation','Result'),
    'C107_JOINED_ACCESS': ('Prepared',),
    'C108_RECONSTRUCTION': ('Plan','Step'),
    'C109_EMPIRICAL_REGENERATION': ('Plan','Step'),
    'C110_JOINT_REGENERATION': ('Plan','Step'),
    'C70_CONSTITUTIVE_RECIPIENT': ('RecipientIntent','Prepared','C6Intent','RecipientCase','Reading'),
    'mastra.participation': ('Participation','Correspondence','Reach','LinkChallenge','Obstruction','Obstructions','PracticeAnalogy','ProfileRival','PracticeDiscovery','TransferRound'),
}
_FAMILY_OPERAND_MODULES = frozenset(('C67_MATERIAL_DISCOVERY','C69_CONTROL_CONSTITUTION',
    'C72_HISTORICAL_FORMATION','C73_RELATIONAL_POSITIONS','C86_LINEAGE_DISCOVERY','C93_SITUATED_OPPORTUNITIES'))


def _qualify_family_replay(root,admitted):
    """Qualify the exact comparison domain, not unrelated scientific graphs.

    All queried native admission records remain deeply immutable. An unrelated
    source-audited ordinary generated dataclass can compare only with its own
    class, not with a C93/C73/history admission operand. Unknown equality,
    class carriers or mutable relevant graphs force the original cold replay.
    """
    from dataclasses import is_dataclass
    from sys import modules
    from types import FunctionType
    from C67_MATERIAL_DISCOVERY import _DIGEST_RECORDS, _immutable_digest_value, _DigestFallback
    if type(admitted) is not tuple or len(admitted)>131072:return False
    kinds={};relevant=[]
    for x in admitted:
        cls=type(x)
        if x is None or cls is str or cls is bool or cls is int or cls is float or cls is tuple:
            relevant.append(x);continue
        if type(cls) is not type:return False
        if cls not in kinds:
            module=cls.__module__;name=cls.__name__;eq=vars(cls).get('__eq__')
            native=name in _DIGEST_RECORDS.get(module,())
            other=name in _FAMILY_NONOPERANDS.get(module,())
            if (not (native or other) or cls.__bases__!=(object,)
                    or cls.__getattribute__ is not object.__getattribute__ or hasattr(cls,'__getattr__')
                    or '__class__' in vars(cls) or module not in modules
                    or vars(modules[module]).get(name) is not cls or not is_dataclass(cls)
                    or not cls.__dataclass_params__.frozen or not cls.__dataclass_params__.eq
                    or type(eq) is not FunctionType or eq.__code__.co_filename!='<string>'
                    or eq.__qualname__!=cls.__qualname__+'.__eq__'):
                return False
            kinds[cls]=native and module in _FAMILY_OPERAND_MODULES
        if kinds[cls]:relevant.append(x)
    try:_immutable_digest_value((root,tuple(relevant)))
    except (_DigestFallback,RecursionError):return False
    return True


def _verify_with_family(root,*,admitted,history_limits=None,lineage_limits=None):
    """Return only the fresh family replay of this exact verification.

    Foreign/mutable carriers keep the original independent cold path.
    No caller-provided receipt or admission result can enter this path.
    """
    def plain(v,keys):
        return v is None or (type(v) is dict and all(type(k) is str and k in keys and type(n) is int for k,n in v.items()))
    p=root.derivation
    eligible=(type(root) is LineageTerminalIntent and type(p) is Prepared
        and type(p.search) is Search and type(p.search.history) is Family
        and root.family is p.search.history and type(admitted) is tuple
        and plain(lineage_limits,('group_budget','node_budget','family_budget'))
        and (history_limits is None or (type(history_limits) is dict and all(
            type(k) is str and k in ('material_limits','gate_limits','state_budget','edge_budget')
            and (plain(v,('budget','alternative_budget')) if k=='material_limits' else
                 plain(v,('node_budget','alternative_budget','actor_budget')) if k=='gate_limits' else type(v) is int)
            for k,v in history_limits.items()))))
    if eligible:
        eligible=_qualify_family_replay(root,admitted)
    if not eligible:
        verify(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        return None
    replay=[]
    if _receive(p,admitted=admitted,warrant=root.warrant,history_limits=history_limits,
                lineage_limits=lineage_limits,replay=replay)!=root:
        raise DiscoveryHold('changed situated terminal root')
    return replay[0] if len(replay)==1 else None
