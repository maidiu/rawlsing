"""C134: temporally local source profiles in a single conditional material life.

A pair of source-local staffing witnesses does not establish an observed
individual transition, a longitudinal count law, or an empirical probability.
Explicit hypothetical semantic transition support is a separate premise.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require
from C133_TEMPORAL_FORMATION_RECIPIENT import read as temporal_read

@dataclass(frozen=True)
class TransitionRule:
    temporal_plan: object
    earlier_profile_plan: object
    later_profile_plan: object
    bearer: str
    # Independently warranted permitted ordered pairs of complete local
    # canonical profile cells; None is an explicit open hypothesis, not
    # equivalence of states. Empty tuple means no modeled transition.
    allowed: tuple | None
    warrant: str

@dataclass(frozen=True)
class Witness:
    earlier_packet: object
    later_packet: object
    earlier_profile: tuple
    later_profile: tuple
    material: object
    earlier_staffing: tuple
    later_staffing: tuple
    historical_qualification: str
    grade: str='PAIRED_LOCAL_EXISTENTIAL_SUPPORT__HYPOTHETICAL_SAME_BEARER'
    individual_transition_probability: None=None
    chronology: str='UNRESOLVED_TIME_GEOMETRY'

@dataclass(frozen=True)
class Reading:
    base: object
    rule: TransitionRule
    witnesses: tuple
    unmatched: tuple
    visited: int
    state: str
    selected: None=None
    individual_transition: None=None
    trajectory_probability: None=None
    actor_state_transition: None=None

    @property
    def chronology(self):
        return getattr(self.base,'chronology','UNRESOLVED_TIME_GEOMETRY')


def _ordinary_cell(value):
    return type(value) is tuple and all(type(v) is str for v in value)


def _allowed_targets(allow):
    if allow is None:return None
    out={}
    for pair in allow:
        if (type(pair) is not tuple or len(pair)!=2
                or not all(_ordinary_cell(v) for v in pair)):return False
        out.setdefault(pair[0],set()).add(pair[1])
    return out


class _PairIndex:
    """Exact right-hand entrance/profile postings, with cold fallback."""
    def __init__(self,rows,slots,allow,targets,index_budget):
        self.rows=rows;self.slots=slots;self.allow=allow;self.targets=targets
        self.ordered=None;self.by_slot=None
        if targets is False or len(rows)>index_budget[0]:return
        index_budget[0]-=len(rows)
        ordered=tuple(rows.items());groups={}
        for j,((scope,packet,profile),_) in enumerate(ordered):
            slot=slots[scope,packet]
            if not _ordinary_cell(slot) or not _ordinary_cell(profile):return
            group=groups.setdefault(slot,{})
            group.setdefault(profile,[]).append(j)
        self.ordered=ordered;self.by_slot=groups

    def matches(self,slot,profile,room):
        if self.by_slot is not None and _ordinary_cell(slot) and _ordinary_cell(profile):
            group=self.by_slot.get(slot,{})
            targets=None if self.targets is None else self.targets.get(profile,())
            # Iterate the smaller domain when explicit admissible targets
            # are much broader than this source-local profile family.
            if targets is None:
                positions=[j for js in group.values() for j in js]
            elif len(targets)<len(group):
                positions=[j for p in targets for j in group.get(p,())]
            else:
                positions=[j for p,js in group.items() if p in targets for j in js]
            for j in sorted(positions):
                if j>=room:break
                yield j,self.ordered[j]
            return
        for j,((scope,packet,p),rows) in enumerate(self.rows.items()):
            if j>=room:break
            if slot!=self.slots[scope,packet] or (self.allow is not None and (profile,p) not in self.allow):continue
            yield j,((scope,packet,p),rows)


def _join(base,rule,*,budget):
    """Existential pairing only, never a common law or universal availability.

    Keep the full local table/schedule witnesses, without Cartesian
    materialization of independent count-table combinations. A pair is
    eligible only along the same exact traversed material history.
    """
    require(type(budget) is int and budget>0 and len(base.profile_readings)==2,
            'bounded paired historical staffing required')
    left,right=base.profile_readings
    date_grade=getattr(base,'chronology','UNRESOLVED_TIME_GEOMETRY')
    if date_grade=='CONTRADICTED_DATED_FORWARD_SUCCESSION':
        return Reading(base,rule,(),tuple((t.predecessor,t.successor,date_grade) for t in base.transitions),
                       0,date_grade)
    if base.state!='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ' or any(
        x.state!='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' for x in (left,right)):
        return Reading(base,rule,(),(),0,'HELD_INCOMPLETE_LOCAL_STAFFING')
    by_left={};by_right={}
    # Source-local packet identities need not be equal even when the literal
    # response codes coincide. Match actual entrance kind/slot, not actor id.
    def entrances(reading):
        out={}
        for c in reading.cases:
            for ent,p in c.provisions:
                for packet,_ in p.entrances:
                    m=packet.material()
                    key=(c.scope,packet.ref)
                    v=(m['entrance'],m['scenario_slot_not_actor_id'])
                    require(key not in out or out[key]==v,'aliased sourcefree entrance')
                    out[key]=v
        return out
    slots=(entrances(base.left),entrances(base.right))
    for i,(reading,index) in enumerate(((left,by_left),(right,by_right))):
        for p in reading.profiles:
            require((p.scope,p.entrance_ref) in slots[i],'profile packet not at actual local entrance')
            require(p.upper is bool(p.witnesses),'changed local existential support')
            for w in p.witnesses:
                index.setdefault(w.episode,{}).setdefault((p.scope,p.entrance_ref,p.profile),[]).append(w)
    out=[];missing=[];visited=0
    allow=None if rule.allowed is None else frozenset(rule.allowed)
    targets=_allowed_targets(allow);right_indexes={};index_budget=[262144]
    for t in base.transitions:
        a=by_left.get(t.predecessor,{})
        b=by_right.get(t.successor,{})
        require(all(k[0]==t.left_scope for k in a) and all(k[0]==t.right_scope for k in b),
                'staffed history differs from exact material transition')
        joined=False
        if a and b:
            if visited>=budget:return Reading(base,rule,(),(),visited,'HELD_PAIRED_PROFILE_BUDGET')
            if t.successor in right_indexes:matcher=right_indexes[t.successor]
            elif len(right_indexes)<4096 and index_budget[0]:
                matcher=right_indexes[t.successor]=_PairIndex(b,slots[1],allow,targets,index_budget)
            else:matcher=_PairIndex(b,slots[1],allow,targets,[0])
            for (ls,lr,lp),lw in a.items():
                if visited>=budget:return Reading(base,rule,(),(),visited,'HELD_PAIRED_PROFILE_BUDGET')
                consumed=0
                for j,((rs,rr,rp),rw) in matcher.matches(slots[0][ls,lr],lp,budget-visited):
                    charge=j+1-consumed
                    if charge>budget-visited:return Reading(base,rule,(),(),budget,'HELD_PAIRED_PROFILE_BUDGET')
                    visited+=charge;consumed=j+1
                    qualified=(any(w.qualified_without_unresolved_history for w in lw)
                               and any(w.qualified_without_unresolved_history for w in rw))
                    out.append(Witness(lr,rr,lp,rp,t,tuple(lw),tuple(rw),
                        'BOTH_LOCAL_PATHS_QUALIFIED' if qualified else 'CONDITIONAL_HISTORY_UNRESOLVED',
                        chronology=date_grade))
                    joined=True
                charge=len(b)-consumed
                if charge>budget-visited:return Reading(base,rule,(),(),budget,'HELD_PAIRED_PROFILE_BUDGET')
                visited+=charge
        if not joined:
            reason=('NO_EARLIER_PROFILE_STAFFING' if not a else 'NO_LATER_PROFILE_STAFFING' if not b
                    else 'NO_ADMITTED_PROFILE_PAIR')
            missing.append((t.predecessor,t.successor,reason))
    return Reading(base,rule,tuple(out),tuple(missing),visited,
                   'COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS')

def _validate_rule(rule,admitted,pair_budget):
    from C133_TEMPORAL_FORMATION_RECIPIENT import Plan
    from C129_FORWARD_PROFILE_STAFFING import Plan as ProfilePlan
    require(type(rule) is TransitionRule and rule in admitted and rule.warrant and rule.bearer
            and type(rule.temporal_plan) is Plan and rule.temporal_plan in admitted
            and all(type(p) is ProfilePlan and p in admitted and p.bearer==rule.bearer
                    for p in (rule.earlier_profile_plan,rule.later_profile_plan))
            and type(pair_budget) is int and pair_budget>0,'unadmitted same-bearer transition hypothesis')
    plans=(rule.earlier_profile_plan,rule.later_profile_plan)
    require(plans[0].claim==plans[1].claim,
            'continuing claim required; retirement/emergence remains separate material history')
    if rule.allowed is not None:
        domains=tuple(tuple(next(a.states for a in p.snapshot.axes if a.name==k)
                            for k,_,_ in p.source_axes) for p in plans)
        require(type(rule.allowed) is tuple and all(type(pair) is tuple and len(pair)==2
                and all(type(cell) is tuple and len(cell)==len(ds)
                        and all(v in d for v,d in zip(cell,ds))
                        for cell,ds in zip(pair,domains)) for pair in rule.allowed)
                and len(set(rule.allowed))==len(rule.allowed),'unbound explicit profile transition relation')
    return plans


def read(left_study,right_study,left_finding,right_finding,rule,*,admitted,entrances,registry,
         pair_budget=65536,profile_limits=None):
    plans=_validate_rule(rule,admitted,pair_budget)
    base=temporal_read(left_study,right_study,left_finding,right_finding,rule.temporal_plan,
                admitted=admitted,entrances=entrances,registry=registry,profile_plans=plans,
                profile_limits=profile_limits)
    result=_join(base,rule,budget=pair_budget)
    # Joining independent evidence after the F7/C129 closing check cannot
    # create a new source lease.
    from C35_TARGET_FAMILY import capture
    from mastra import recipient as r
    for p,s,f in zip(plans,(left_study,right_study),(left_finding,right_finding)):
        require(capture(s)==p.snapshot and p in admitted,'changed local profile source')
        r._resolve(s,f)
    require(rule in admitted,'changed hypothetical transition premise')
    return result
