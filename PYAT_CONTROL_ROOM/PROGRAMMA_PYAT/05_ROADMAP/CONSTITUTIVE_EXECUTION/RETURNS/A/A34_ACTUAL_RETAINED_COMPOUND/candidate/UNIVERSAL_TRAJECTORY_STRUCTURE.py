"""Universal time-indexed structural trajectories, persistence and interventions.

Uses arbitrary finite StructuralAccount equations over an explicitly ordered
time tuple. Persistent exogenous variables retain one background value across
times; explicit interventions override a variable at their time. No clock or
domain ontology is assumed and no probability is inferred.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import prod
from pathlib import Path
from hashlib import sha256
from UNIVERSAL_STRUCTURAL_EXPLANATION import (
    StructuralAccount, abduce, entity_observations, canonical_assignment, _clean_assignment, _evaluate,
    _projection_plan, _prefix_rectangles,
    _pack_checkpoint, _unpack_checkpoint, _checkpoint_number, structural_account_from_data,
    TemporalCoordinate, TemporalStage, TemporalTransition, TemporalComposition,
    compose_temporal_account, begin_temporal_prediction,
    StructuralEvidenceBinding, begin_rival_prediction, begin_evidence_rival_prediction,
    begin_evidence_counterfactual_prediction, begin_aligned_evidence_prediction,
    begin_counterfactual_prediction,
    EvidenceMechanismRegime, EvidenceMechanismFamily, begin_evidence_mechanism_family,
    checkpoint_evidence_mechanism_family, restore_evidence_mechanism_family,
)
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric, CanonicalValue, canonical, Entity, MODES


_TEMPORAL_GRAIN_KINDS = ('POINT', 'POOLED_INTERVAL')


@dataclass(frozen=True)
class TemporalGrain:
    """Explicit temporal observation grain: true point coordinate vs pooled interval."""
    label: str
    kind: str = 'POINT'
    start: str | None = None
    end: str | None = None

    def __post_init__(self):
        if type(self.label) is not str or not self.label.strip():
            raise ValueError('nonempty temporal label required')
        if self.kind not in _TEMPORAL_GRAIN_KINDS:
            raise ValueError('temporal grain kind must be POINT or POOLED_INTERVAL')
        if self.kind == 'POOLED_INTERVAL':
            if (type(self.start) is not str or not self.start.strip()
                    or type(self.end) is not str or not self.end.strip()
                    or self.start > self.end):
                raise ValueError('POOLED_INTERVAL requires ordered nonempty (start, end) bounds')
        else:
            if self.start is not None and (type(self.start) is not str or not self.start.strip()):
                raise ValueError('optional POINT start must be nonempty string')
            if self.end is not None and self.end != self.start:
                raise ValueError('POINT grain cannot span distinct start and end bounds')


@dataclass(frozen=True)
class PointVelocitySummary:
    account_id: str
    from_time: str
    to_time: str
    variable: str
    transitions: tuple
    compatible_paths: int
    complete: bool
    status: str


@dataclass(frozen=True)
class TrajectoryPath:
    assignments: tuple


@dataclass(frozen=True)
class TrajectoryExplanation:
    account_id: str
    times: tuple
    persistent: tuple
    paths: tuple
    worlds_checked: int
    complete: bool
    status: str


@dataclass(frozen=True)
class TrajectoryOutcome:
    account_id: str
    outcome: str
    times: tuple
    sequences: tuple
    compatible_paths: int
    complete: bool
    status: str


def _times(times):
    if type(times) is not tuple or not times or any(type(t) is not str or not t.strip() for t in times):
        raise ValueError('explicit nonempty ordered time tuple required')
    if len(set(times)) != len(times):
        raise ValueError('time labels must be unique')
    return times


def _validate_time_grains(times, time_grains):
    if time_grains is None:
        return {}
    if type(time_grains) not in (tuple, list) or any(type(g) is not TemporalGrain for g in time_grains):
        raise ValueError('time_grains must be sequence of TemporalGrain')
    if not time_grains:
        return {}
    by_label = {}
    for g in time_grains:
        if g.label not in times:
            raise ValueError('TemporalGrain label not in declared times')
        if g.label in by_label and by_label[g.label] != g:
            raise ValueError('conflicting TemporalGrain for time label')
        by_label[g.label] = g
    return by_label


def _persistent(account, persistent):
    if type(persistent) is not tuple or any(type(v) is not str for v in persistent):
        raise ValueError('persistent variables must be tuple of names')
    if len(set(persistent)) != len(persistent):
        raise ValueError('duplicate persistent variable')
    if not set(persistent) <= set(account._exogenous):
        raise ValueError('persistent variables must be exogenous')
    return tuple(sorted(persistent))


def _schedule(account, times, interventions):
    raw = {} if interventions is None else interventions
    if type(raw) is not dict:
        raise ValueError('interventions must be mapping by time')
    out = {}
    for t, acts in raw.items():
        if t not in times:
            raise ValueError('intervention time not in trajectory times')
        out[t] = _clean_assignment(account, acts, 'intervention')
    return out


def abduce_trajectory(account, observations, times, *, persistent=(),
                      interventions=None, max_worlds=4096,
                      time_grains=(), allow_pooled_intervals=True):
    if type(account) is not StructuralAccount:
        raise ValueError('StructuralAccount required')
    times = _times(times)
    grains = _validate_time_grains(times, time_grains)
    if type(allow_pooled_intervals) is not bool:
        raise ValueError('allow_pooled_intervals must be bool')
    persistent = _persistent(account, persistent)
    if type(observations) is not dict or not set(observations) <= set(times):
        raise ValueError('observations must be dict keyed by declared times')
    if type(max_worlds) is not int or not 1 <= max_worlds <= 1048576:
        raise ValueError('bounded max_worlds required')
    if not allow_pooled_intervals and any(g.kind == 'POOLED_INTERVAL' for g in grains.values()):
        return TrajectoryExplanation(
            account.id, times, persistent, (), 0, True,
            'HELD_POOLED_INTERVAL_DISALLOWED_FOR_POINT_TRAJECTORY',
        )
    schedule = _schedule(account, times, interventions)
    checked = 0
    complete = True
    by_time = []
    for t in times:
        result = abduce(account, observations.get(t, {}), interventions=canonical_assignment(schedule.get(t, {})),
                        max_worlds=max_worlds)
        checked += result.worlds_checked
        if not result.complete:
            complete = False
        if result.complete and not result.compatible_exogenous:
            return TrajectoryExplanation(account.id, times, persistent, (), checked,
                                         True, 'INCOMPATIBLE')
        groups = defaultdict(list)
        for world in result.compatible_exogenous:
            row = dict(world)
            signature = tuple((p, row[p]) for p in persistent)
            groups[signature].append(tuple(sorted((v, x) for v, x in row.items()
                                                  if v not in persistent)))
        by_time.append(groups)
    common = set(by_time[0])
    for groups in by_time[1:]:
        common &= set(groups)
    if not common:
        return TrajectoryExplanation(account.id, times, persistent, (), checked,
                                     complete, 'INCOMPATIBLE' if complete else 'BOUNDED_SEARCH_INCOMPLETE')
    paths = []
    bounded = False
    for signature in sorted(common):
        choices = [by_time[i][signature] for i in range(len(times))]
        for combo in product(*choices):
            if len(paths) >= max_worlds:
                bounded = True
                break
            rows = []
            for t, extras in zip(times, combo):
                exog = dict(signature)
                exog.update(dict(extras))
                rows.append((t, tuple(sorted(exog.items()))))
            paths.append(TrajectoryPath(tuple(rows)))
        if bounded:
            break
    if bounded:
        complete = False
    status = 'COMPATIBLE_TRAJECTORIES' if complete and paths else (
        'BOUNDED_SEARCH_INCOMPLETE' if not complete else 'INCOMPATIBLE')
    return TrajectoryExplanation(account.id, times, persistent, tuple(paths),
                                 checked, complete, status)


def derive_point_velocity(account, observations, times, variable, *,
                          time_grains, from_time=None, to_time=None,
                          persistent=(), interventions=None, max_worlds=4096):
    """Derive point-to-point state transitions only when both endpoints are POINT grains.

    Refuses inferred point velocity whenever either endpoint is a POOLED_INTERVAL
    or lacks an explicit POINT grain declaration.
    """
    if type(account) is not StructuralAccount or variable not in account._domain_map:
        raise ValueError('StructuralAccount and declared variable required')
    times = _times(times)
    if len(times) < 2:
        raise ValueError('at least two ordered times required for point velocity')
    t_from = times[0] if from_time is None else from_time
    t_to = times[-1] if to_time is None else to_time
    if t_from not in times or t_to not in times or times.index(t_from) >= times.index(t_to):
        raise ValueError('ordered endpoint times within trajectory required')
    grains = _validate_time_grains(times, time_grains)
    g_from = grains.get(t_from)
    g_to = grains.get(t_to)
    if g_from is None or g_to is None:
        raise ValueError('explicit TemporalGrain required for both velocity endpoints')
    _schedule(account, times, interventions)
    if type(observations) is not dict or not set(observations) <= set(times):
        raise ValueError('observations must be dict keyed by declared times')
    idx_from = times.index(t_from)
    idx_to = times.index(t_to)
    prev_coord = None
    for t_lbl in times[idx_from:idx_to + 1]:
        g_cur = grains.get(t_lbl)
        if g_cur is not None and g_cur.kind == 'POINT' and g_cur.start is not None:
            if prev_coord is not None and g_cur.start <= prev_coord:
                raise ValueError('explicit POINT start coordinates must increase strictly along trajectory')
            prev_coord = g_cur.start
    if any(grains.get(t) is not None and grains[t].kind == 'POOLED_INTERVAL' for t in (t_from, t_to)):
        return PointVelocitySummary(
            account.id, t_from, t_to, variable, (), 0, True,
            'HELD_POOLED_INTERVAL_NO_POINT_VELOCITY',
        )
    outcome = trajectory_intervention_bounds(
        account, observations, times,
        interventions,
        variable, persistent=persistent, max_worlds=max_worlds,
        time_grains=time_grains, allow_pooled_intervals=True,
    )
    pair_counts = Counter()
    for seq, mult in outcome.sequences:
        pair_counts[(seq[idx_from], seq[idx_to])] += mult
    return PointVelocitySummary(
        account.id, t_from, t_to, variable,
        tuple(sorted(pair_counts.items())), outcome.compatible_paths, outcome.complete,
        'EXACT_POINT_TRANSITIONS' if outcome.status == 'EXACT_COMPATIBLE_TRAJECTORIES' else outcome.status,
    )


def trajectory_observations(fabric, entity, times, *, context=None):
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    times = _times(times)
    # The retained evidence interface returns canonical JSON text, not raw
    # string values. Preserve the incumbent quoted-string representation and
    # explicitly carry all other canonical values across the public boundary.
    return {t: {v: x if x.startswith('"') else CanonicalValue(x)
                for v,x in entity_observations(fabric,entity,at=t,context=context).items()} for t in times}


def _count_trajectory_prefix(choices, count):
    """Count outcomes over the exact lexical Cartesian prefix of path choices."""
    counts = Counter()
    for rectangle in _prefix_rectangles(choices, count):
        multiplicities = tuple(tuple(Counter(column).items()) for column in rectangle)
        for combination in product(*multiplicities):
            counts[tuple(value for value, _ in combination)] += prod(n for _, n in combination)
    return counts


def trajectory_intervention_bounds(account, observations, times, interventions, outcome, *,
                                   persistent=(), max_worlds=4096,
                                   time_grains=(), allow_pooled_intervals=True):
    if type(account) is not StructuralAccount or outcome not in account._domain_map:
        raise ValueError('StructuralAccount and declared outcome required')
    times = _times(times)
    grains = _validate_time_grains(times, time_grains)
    if type(allow_pooled_intervals) is not bool:
        raise ValueError('allow_pooled_intervals must be bool')
    schedule = _schedule(account, times, interventions)
    persistent = _persistent(account, persistent)
    if type(observations) is not dict or not set(observations) <= set(times):
        raise ValueError('observations must be dict keyed by declared times')
    if type(max_worlds) is not int or not 1 <= max_worlds <= 1048576:
        raise ValueError('bounded max_worlds required')
    if not allow_pooled_intervals and any(g.kind == 'POOLED_INTERVAL' for g in grains.values()):
        return TrajectoryOutcome(
            account.id, outcome, times, (), 0, True,
            'HELD_POOLED_INTERVAL_DISALLOWED_FOR_POINT_TRAJECTORY',
        )
    by_time = []
    complete = True
    for t in times:
        result = abduce(account, observations.get(t, {}), interventions={}, max_worlds=max_worlds)
        if not result.complete:
            complete = False
        if result.complete and not result.compatible_exogenous:
            return TrajectoryOutcome(account.id, outcome, times, (), 0, True, 'INCOMPATIBLE')
        groups = defaultdict(list)
        for world in result.compatible_exogenous:
            row = dict(world)
            signature = tuple((p, row[p]) for p in persistent)
            groups[signature].append(world)
        by_time.append(groups)
    common = set(by_time[0])
    for groups in by_time[1:]:
        common &= set(groups)
    if not common and complete:
        return TrajectoryOutcome(account.id, outcome, times, (), 0, True, 'INCOMPATIBLE')
    plans = tuple(_projection_plan(account, schedule.get(t, {}), (outcome,)) for t in times)
    counts = Counter()
    retained = 0
    for signature in sorted(common):
        available = prod(len(groups[signature]) for groups in by_time)
        take = min(available, max_worlds - retained)
        if take < available:
            complete = False
        if not take:
            break
        # Compress outcome multiplicities within each lexical prefix rectangle.
        # The original compatible path order and cap remain unchanged.
        columns = tuple(tuple(plan(tuple(x for _, x in world))[0] for world in groups[signature])
                        for plan, groups in zip(plans, by_time))
        counts.update(_count_trajectory_prefix(columns, take))
        retained += take
        if take < available:
            break
    return TrajectoryOutcome(account.id, outcome, times, tuple(sorted(counts.items())), retained,
                             complete, 'EXACT_COMPATIBLE_TRAJECTORIES' if complete
                             else 'BOUNDED_SEARCH_INCOMPLETE')



@dataclass(frozen=True)
class TrajectoryScenario:
    label: str
    schedule: tuple
    outcomes: tuple


@dataclass(frozen=True)
class JointTrajectoryResult:
    account_id: str
    times: tuple
    persistent: tuple
    scenarios: tuple
    factual_schedule: tuple
    observations: tuple
    logical_paths: int
    compatible_paths: int
    counts: tuple
    status: str


@dataclass(frozen=True)
class JointTrajectoryProgress:
    state: str
    logical_paths: int
    work_units: int
    persistent_checks: int
    local_checks: int
    sequence_joins: int
    result: JointTrajectoryResult | None


class JointTrajectorySearch:
    """Full-space exact paired trajectories, factored by persistent roots.

    A unit is one persistent signature, one local projection, or one sequence
    join; it is not a time/byte allowance. Each time's local choices are
    independent conditional on the persistent roots. All alternatives use
    the same local root assignment. This assumes no endogenous cross-time
    edges: use composed structural accounts when those are required.
    """
    def __init__(self,account,times,persistent,observations,factual,scenarios):
        self._account=account;self._times=times;self._persistent=persistent
        self._observations=observations;self._factual=factual;self._scenarios=scenarios
        roots=account._exogenous;domains=tuple(account._domain_map[v] for v in roots)
        shared=frozenset(i for i,v in enumerate(roots) if v in persistent)
        self._logical_paths=prod(len(d) if i in shared else len(d)**len(times) for i,d in enumerate(domains))
        plans=[];needed=set()
        for t in times:
            obs=dict(dict(observations)[t]);acts=dict(dict(factual)[t])
            check=_projection_plan(account,acts,tuple(obs));expected=tuple(obs.values())
            alternatives=tuple(_projection_plan(account,dict(dict(s.schedule)[t]),s.outcomes) for s in scenarios)
            relevant=set(check.input_indices)
            for plan in alternatives:relevant.update(plan.input_indices)
            needed.update(relevant & shared)
            local=tuple(sorted(relevant-shared))
            weight=prod(len(d) for i,d in enumerate(domains) if i not in shared and i not in relevant)
            plans.append((check,expected,alternatives,local,weight))
        self._shared=tuple(sorted(needed));self._domains=domains;self._plans=tuple(plans)
        self._shared_weight=prod(len(domains[i]) for i in shared-needed)
        self._counts=Counter();self._state='UNSEARCHED';self._result=None
        self._work=0;self._persistent_checks=0;self._local_checks=0;self._sequence_joins=0
        self._events=self._search()

    def _search(self):
        domains=self._domains
        for shared_values in product(*(domains[i] for i in self._shared)):
            yield 'PERSISTENT',None
            combo=[None]*len(domains)
            for i,v in zip(self._shared,shared_values):combo[i]=v
            columns=[]
            for check,expected,alternatives,local,weight in self._plans:
                counts=Counter()
                for local_values in product(*(domains[i] for i in local)):
                    for i,v in zip(local,local_values):combo[i]=v
                    if check(combo)==expected:
                        counts[tuple(plan(combo) for plan in alternatives)]+=weight
                    yield 'LOCAL',None
                if not counts:break
                columns.append(tuple(counts.items()))
            else:
                for entries in product(*columns):
                    key=tuple(values for values,_ in entries)
                    yield 'JOIN',(key,self._shared_weight*prod(n for _,n in entries))

    def progress(self):
        return JointTrajectoryProgress(self._state,self._logical_paths,self._work,self._persistent_checks,
                                       self._local_checks,self._sequence_joins,self._result)

    def advance(self,work_budget):
        if type(work_budget) is not int or work_budget<1:raise ValueError('positive trajectory work budget required')
        if self._state=='FAILED':raise RuntimeError('trajectory search failed')
        if self._state=='COMPLETE':return self.progress()
        try:
            for _ in range(work_budget):
                try:kind,data=next(self._events)
                except StopIteration:
                    compatible=sum(self._counts.values())
                    if compatible>self._logical_paths:raise RuntimeError('trajectory multiplicity not conserved')
                    self._result=JointTrajectoryResult(self._account.id,self._times,self._persistent,self._scenarios,
                        self._factual,self._observations,self._logical_paths,compatible,tuple(sorted(self._counts.items())),
                        'EXACT_COMPATIBLE_TRAJECTORIES' if compatible else 'INCOMPATIBLE')
                    self._state='COMPLETE';break
                self._work+=1
                if kind=='PERSISTENT':self._persistent_checks+=1
                elif kind=='LOCAL':self._local_checks+=1
                else:
                    self._sequence_joins+=1;key,n=data;self._counts[key]+=n
        except BaseException:
            self._state='FAILED';raise
        return self.progress()


def begin_joint_trajectory_prediction(account,observations,times,scenarios,*,persistent=(),factual_interventions=None,durable=False):
    """Full-space paired schedules on one shared compatible latent trajectory.

    Each scenario is (label, time-indexed intervention mapping, outcome
    tuple). Count keys are time-major, then scenario-major, then outcome
    coordinates in supplied order. Factual actions, if supplied, qualify the
    observations only; alternative schedules are explicit, not implicit edits.
    Counts are logical multiplicities, not probabilities or identified effects.
    """
    if type(account) is not StructuralAccount:raise ValueError('StructuralAccount required')
    times=_times(times);persistent=_persistent(account,persistent)
    if type(observations) is not dict or not set(observations)<=set(times):raise ValueError('observations must be dict keyed by declared times')
    obs=tuple((t,tuple(_clean_assignment(account,observations.get(t,{}),'observation').items())) for t in times)
    def schedule(raw):
        acts=_schedule(account,times,raw)
        return tuple((t,tuple(acts.get(t,{}).items())) for t in times)
    factual=schedule(factual_interventions)
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty trajectory scenarios required')
    specs=[];labels=set()
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('trajectory scenario triple required')
        label,acts,outcomes=row
        if type(label) is not str or not label.strip() or label in labels:raise ValueError('unique nonempty scenario label required')
        if (type(outcomes) is not tuple or not outcomes or any(type(v) is not str or v not in account._domain_map for v in outcomes)
                or len(set(outcomes))!=len(outcomes)):raise ValueError('unique declared outcome coordinates required')
        specs.append(TrajectoryScenario(label,schedule(acts),outcomes));labels.add(label)
    if type(durable) is not bool:raise ValueError('explicit durable flag required')
    return (DurableJointTrajectorySearch if durable else JointTrajectorySearch)(account,times,persistent,obs,factual,tuple(specs))


def _rank_values(domains,rank):
    values=[None]*len(domains)
    for i in range(len(domains)-1,-1,-1):
        rank,digit=divmod(rank,len(domains[i]));values[i]=domains[i][digit]
    if rank:raise ValueError('trajectory rank outside domain')
    return tuple(values)


class DurableJointTrajectorySearch(JointTrajectorySearch):
    """Same weighted search, explicit mixed-radix cursors instead of a generator."""
    def __init__(self,*args):
        super().__init__(*args)
        self._events=self._cursor_events()
        self._shared_domains=tuple(self._domains[i] for i in self._shared)
        self._shared_total=prod(map(len,self._shared_domains))
        self._shared_rank=0;self._phase='SHARED';self._time_index=0;self._local_rank=0
        self._join_rank=0;self._columns=[];self._local_counts=Counter()

    def _cursor_events(self):
        while True:
            try:event=self._next_event()
            except StopIteration:return
            yield event

    def _combo(self):
        combo=[None]*len(self._domains)
        for i,v in zip(self._shared,_rank_values(self._shared_domains,self._shared_rank)):combo[i]=v
        return combo

    def _next_event(self):
        while self._shared_rank<self._shared_total:
            if self._phase=='SHARED':
                self._phase='LOCAL';return 'PERSISTENT',None
            if self._phase=='LOCAL':
                check,expected,alternatives,local,weight=self._plans[self._time_index]
                ds=tuple(self._domains[i] for i in local)
                if self._local_rank<prod(map(len,ds)):
                    combo=self._combo()
                    for i,v in zip(local,_rank_values(ds,self._local_rank)):combo[i]=v
                    self._local_rank+=1
                    if check(combo)==expected:self._local_counts[tuple(plan(combo) for plan in alternatives)]+=weight
                    return 'LOCAL',None
                if not self._local_counts:self._next_shared();continue
                self._columns.append(tuple(self._local_counts.items()));self._local_counts=Counter();self._local_rank=0
                self._time_index+=1
                if self._time_index==len(self._plans):self._phase='JOIN'
                continue
            if self._join_rank<prod(map(len,self._columns)):
                entries=_rank_values(self._columns,self._join_rank);self._join_rank+=1
                return 'JOIN',(tuple(values for values,_ in entries),self._shared_weight*prod(n for _,n in entries))
            self._next_shared()
        raise StopIteration

    def _next_shared(self):
        self._shared_rank+=1;self._phase='SHARED';self._time_index=0;self._local_rank=0
        self._join_rank=0;self._columns=[];self._local_counts=Counter()

    def checkpoint(self,key):
        if self._state=='FAILED':raise ValueError('failed trajectory cannot be checkpointed')
        return _pack_checkpoint('UNIVERSAL_JOINT_TRAJECTORY@1',{
            'trajectory_code':_checked_trajectory_source_pin(),'account':self._account.id,
            'times':self._times,'persistent':self._persistent,'obs':self._observations,'factual':self._factual,
            'scenarios':[(s.label,s.schedule,s.outcomes) for s in self._scenarios],
            'state':self._state,'shared':hex(self._shared_rank),'phase':self._phase,'time':self._time_index,
            'local':hex(self._local_rank),'join':hex(self._join_rank),
            'columns':[[(k,hex(n)) for k,n in col] for col in self._columns],
            'local_counts':[(k,hex(n)) for k,n in self._local_counts.items()],
            'counts':[(k,hex(n)) for k,n in sorted(self._counts.items())],
            'work':[hex(n) for n in (self._work,self._persistent_checks,self._local_checks,self._sequence_joins)]},key)


def _trajectory_source_pin():
    return sha256(Path(__file__).read_bytes()).hexdigest()


_TRAJECTORY_SOURCE_PIN=_trajectory_source_pin()


def _checked_trajectory_source_pin():
    if _trajectory_source_pin()!=_TRAJECTORY_SOURCE_PIN:raise ValueError('loaded trajectory source changed')
    return _TRAJECTORY_SOURCE_PIN


def restore_joint_trajectory_prediction(account,checkpoint,key):
    data=_unpack_checkpoint('UNIVERSAL_JOINT_TRAJECTORY@1',checkpoint,key)
    if data['trajectory_code']!=_checked_trajectory_source_pin():raise ValueError('trajectory source changed')
    if type(account) is not StructuralAccount or account.id!=data['account']:raise ValueError('trajectory account changed')
    account=structural_account_from_data(account.data(),expected_id=account.id)
    def mapping(rows):return {t:canonical_assignment(dict(a)) for t,a in rows}
    scenarios=tuple((label,mapping(acts),tuple(outs)) for label,acts,outs in data['scenarios'])
    s=begin_joint_trajectory_prediction(account,mapping(data['obs']),tuple(data['times']),scenarios,
        persistent=tuple(data['persistent']),factual_interventions=mapping(data['factual']),durable=True)
    shared=_checkpoint_number(data['shared']);local=_checkpoint_number(data['local']);join=_checkpoint_number(data['join'])
    phase=data['phase'];time=data['time'];state=data['state']
    if shared>s._shared_total or phase not in ('SHARED','LOCAL','JOIN') or state not in ('UNSEARCHED','COMPLETE') or type(time) is not int:
        raise ValueError('invalid trajectory cursor')
    if phase=='SHARED' and (time or local or join or data['columns'] or data['local_counts']):raise ValueError('invalid shared cursor')
    if phase=='LOCAL' and (shared>=s._shared_total or not 0<=time<len(s._plans) or join):raise ValueError('invalid local cursor')
    if phase=='JOIN' and (shared>=s._shared_total or time!=len(s._plans) or local or data['local_counts']):raise ValueError('invalid join cursor')
    if (state=='COMPLETE')!=(shared==s._shared_total):raise ValueError('invalid trajectory completion')
    def outcome(raw):
        if type(raw) is not list or len(raw)!=len(s._scenarios):raise ValueError('invalid trajectory outcome')
        result=tuple(tuple(xs) for xs in raw)
        if any(len(xs)!=len(spec.outcomes) or any(x not in account._domain_map[v] for x,v in zip(xs,spec.outcomes)) for xs,spec in zip(result,s._scenarios)):
            raise ValueError('invalid trajectory outcome coordinate')
        return result
    def counts(rows,parse):
        out=Counter()
        for raw,n in rows:
            k=parse(raw);n=_checkpoint_number(n)
            if not n or k in out:raise ValueError('invalid trajectory multiplicity')
            out[k]=n
        return out
    if len(data['columns'])!=time:raise ValueError('invalid trajectory column count')
    columns=[]
    for i,rows in enumerate(data['columns']):
        col=counts(rows,outcome);_,_,_,indices,weight=s._plans[i]
        if not col or sum(col.values())>weight*prod(len(s._domains[j]) for j in indices) or any(n%weight for n in col.values()):raise ValueError('invalid trajectory column multiplicity')
        columns.append(tuple(col.items()))
    current=counts(data['local_counts'],outcome)
    if phase=='LOCAL':
        _,_,_,indices,weight=s._plans[time]
        if local>prod(len(s._domains[j]) for j in indices) or sum(current.values())>local*weight or any(n%weight for n in current.values()):raise ValueError('invalid local multiplicity')
    elif current:raise ValueError('unexpected local multiplicity')
    if phase=='JOIN' and join>prod(map(len,columns)):raise ValueError('invalid sequence cursor')
    def sequence(raw):
        if type(raw) is not list or len(raw)!=len(s._times):raise ValueError('invalid trajectory sequence')
        return tuple(outcome(x) for x in raw)
    totals=counts(data['counts'],sequence)
    if sum(totals.values())>s._logical_paths:raise ValueError('trajectory multiplicity exceeded')
    work,p,l,j=map(_checkpoint_number,data['work'])
    if work!=p+l+j or p!=shared+(phase!='SHARED') or l<local or j<join or len(totals)>j:raise ValueError('invalid trajectory work counters')
    s._shared_rank=shared;s._phase=phase;s._time_index=time;s._local_rank=local;s._join_rank=join
    s._columns=columns;s._local_counts=current;s._counts=totals
    s._work=work;s._persistent_checks=p;s._local_checks=l;s._sequence_joins=j
    if state=='COMPLETE':s.advance(1)
    return s


@dataclass(frozen=True)
class RelationalCoordinate:
    entity: Entity
    time: str
    variable: str

    def __post_init__(self):
        if type(self.entity) is not Entity or any(type(v) is not str or not v.strip() for v in (self.time,self.variable)):
            raise ValueError('typed entity, time and variable required')

    def temporal(self):
        return TemporalCoordinate(canonical([self.entity.data(),self.time]),self.variable)


@dataclass(frozen=True)
class RelationalStage:
    entity: Entity
    time: str
    account: StructuralAccount

    def __post_init__(self):
        if type(self.entity) is not Entity or type(self.time) is not str or not self.time.strip() or type(self.account) is not StructuralAccount:
            raise ValueError('typed relational stage required')

    def temporal(self):
        return TemporalStage(canonical([self.entity.data(),self.time]),self.account)


@dataclass(frozen=True)
class RelationalLink:
    target: RelationalCoordinate
    parents: tuple
    table: tuple

    def __post_init__(self):
        if type(self.target) is not RelationalCoordinate or type(self.parents) is not tuple or not self.parents or any(type(p) is not RelationalCoordinate for p in self.parents):
            raise ValueError('typed relational link required')
        if len(set(self.parents))!=len(self.parents):raise ValueError('duplicate relational parent')
        transition=TemporalTransition(self.target.temporal(),tuple(p.temporal() for p in self.parents),self.table)
        object.__setattr__(self,'table',transition.table)

    def temporal(self):
        table=tuple((tuple(CanonicalValue(x) for x in ins),CanonicalValue(out)) for ins,out in self.table)
        return TemporalTransition(self.target.temporal(),tuple(p.temporal() for p in self.parents),table)


@dataclass(frozen=True)
class RelationalVariableDAG:
    """A variable-acyclic same-time interaction, not an ordered stage DAG."""
    stages: tuple
    transitions: tuple
    account: StructuralAccount

    def name(self,coordinate):
        if type(coordinate) is not TemporalCoordinate or coordinate.name not in self.account._domain_map:
            raise ValueError('unknown relational variable coordinate')
        return coordinate.name

    def binding(self,coordinate,entity,predicate,*,at,context=(),unit='',modes=MODES):
        return StructuralEvidenceBinding(self.name(coordinate),entity,predicate,at,context,unit,modes)


@dataclass(frozen=True)
class RelationalComposition:
    times: tuple
    stages: tuple
    links: tuple
    persistent: tuple
    composition: TemporalComposition | RelationalVariableDAG

    @property
    def account(self):return self.composition.account

    def coordinate(self,c):
        if type(c) is not RelationalCoordinate:raise ValueError('typed relational coordinate required')
        tc=c.temporal();self.composition.name(tc);return tc

    def binding(self,c,predicate,*,context=(),unit='',modes=MODES):
        tc=self.coordinate(c)
        return self.composition.binding(tc,c.entity,predicate,at=c.time,context=context,unit=unit,modes=modes)


def compose_relational_trajectory(name,times,stages,links=(),*,persistent=()):
    """Use D41 composition for declared multi-entity, time-indexed mechanisms.

    Later stages may depend on earlier stages and same-time stages in an
    explicitly acyclic stage graph. A persistent coordinate denotes equality
    of a named local exogenous variable across that entity's declared stages,
    not across entities; a separate shared background feeds each local stage.
    A local intervention does not change the shared root or its other copies;
    explicit causal links may still propagate its effect. No inference of
    interaction, entity correspondence, stationarity or missing stages.
    A same-time stage cycle is permitted only when the complete variable
    graph is acyclic. The ordinary ordered-stage route is unchanged.
    """
    times=_times(times);time_rank={t:i for i,t in enumerate(times)}
    if type(stages) is not tuple or not stages or any(type(s) is not RelationalStage for s in stages):raise ValueError('nonempty typed relational stages required')
    if type(links) is not tuple or any(type(l) is not RelationalLink for l in links):raise ValueError('typed relational links required')
    if type(persistent) is not tuple:raise ValueError('persistent entity-variable tuple required')
    by_stage={(s.entity,s.time):s for s in stages}
    if len(by_stage)!=len(stages) or any(t not in time_rank for _,t in by_stage):raise ValueError('unique stages at declared times required')
    def stage_key(s):return (time_rank[s.time],s.temporal().label)
    bridges=list(links);seen=set();background_domains=[];background_links=[]
    background_label=canonical(['relational-shared-background',name])
    for row in persistent:
        if type(row) is not tuple or len(row)!=2:raise ValueError('persistent entity-variable pair required')
        e,v=row
        if type(e) is not Entity or type(v) is not str or not v.strip() or row in seen:raise ValueError('unique typed persistent pair required')
        members=sorted((s for s in stages if s.entity==e),key=stage_key)
        if not members or any(v not in s.account._exogenous for s in members):raise ValueError('persistent variable must be locally exogenous at every declared entity stage')
        domain=members[0].account._domain_map[v]
        if any(set(s.account._domain_map[v])!=set(domain) for s in members):raise ValueError('persistent domains differ')
        root=canonical([e.data(),v]);background_domains.append((root,tuple(CanonicalValue(x) for x in domain)))
        source=TemporalCoordinate(background_label,root)
        for s in members:
            target=RelationalCoordinate(e,s.time,v)
            background_links.append((target,TemporalTransition(target.temporal(),(source,),tuple(((CanonicalValue(x),),CanonicalValue(x)) for x in domain))))
        seen.add(row)
    incoming={key:set() for key in by_stage};outgoing={key:set() for key in by_stage};targets=set()
    def owner(c):
        key=(c.entity,c.time)
        if key not in by_stage or c.variable not in by_stage[key].account._domain_map:raise ValueError('unknown relational coordinate')
        return key
    for target,_ in background_links:
        targets.add(target)
    for link in bridges:
        target=owner(link.target)
        if link.target in targets or link.target.variable not in by_stage[target].account._exogenous:raise ValueError('unique locally exogenous bridge target required')
        targets.add(link.target)
        for p in link.parents:
            parent=owner(p)
            if parent==target or time_rank[parent[1]]>time_rank[target[1]]:raise ValueError('link requires another nonfuture stage')
            incoming[target].add(parent);outgoing[parent].add(target)
    # Topologically order within supplied time order; no lexical inference of causation.
    ordered=[];variable_dag=False
    for t in times:
        remaining={key for key in by_stage if key[1]==t}
        while remaining:
            ready=sorted((key for key in remaining if not incoming[key]),key=lambda k:by_stage[k].temporal().label)
            if not ready:
                # Only same-time dependencies can remain here. The structural
                # owner's complete variable-DAG validation decides this case.
                variable_dag=True
                ready=sorted(remaining,key=lambda k:by_stage[k].temporal().label)
            for key in ready:
                ordered.append(by_stage[key]);remaining.remove(key)
                for dependent in outgoing[key]:incoming[dependent].discard(key)
    local_stages=tuple(s.temporal() for s in ordered)
    transitions=tuple(l.temporal() for l in bridges)
    if background_domains:
        background=StructuralAccount('relational-shared-background',tuple(background_domains),(),'Declared shared exogenous background')
        local_stages=(TemporalStage(background_label,background),)+local_stages
        transitions=tuple(t for _,t in background_links)+transitions
    if not variable_dag:
        composed=compose_temporal_account(name,local_stages,transitions)
    else:
        # Reuse the incumbent stage renaming and table construction. Bridges
        # have already passed target uniqueness, scope and nonfuture checks;
        # let StructuralAccount validate the actual complete variable graph.
        base=compose_temporal_account(name,local_stages,()).account
        domains=tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in base.domains)
        equations=base.equations+tuple(t.equation() for t in transitions)
        description=canonical({'composition':'relational-variable-dag','times':times,
                               'stages':[(s.label,s.account.id) for s in local_stages],
                               'transitions':sorted(t.id for t in transitions)})
        composed=RelationalVariableDAG(local_stages,transitions,StructuralAccount(name,domains,equations,description))
    return RelationalComposition(times,tuple(ordered),links,persistent,composed)


def _relational_assignment(composition,mapping):
    if type(mapping) is not dict:raise ValueError('relational assignment mapping required')
    return {composition.coordinate(c):v for c,v in mapping.items()}


def _relational_scenarios(composition,scenarios):
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty relational scenarios required')
    out=[]
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('relational scenario triple required')
        label,actions,outcomes=row
        if type(outcomes) is not tuple:raise ValueError('relational outcome tuple required')
        out.append((label,_relational_assignment(composition,actions),tuple(composition.coordinate(c) for c in outcomes)))
    return tuple(out)


def begin_relational_prediction(composition,observations,scenarios,*,max_worlds=None):
    if type(composition) is not RelationalComposition:raise ValueError('relational composition required')
    obs=_relational_assignment(composition,observations);specs=_relational_scenarios(composition,scenarios)
    if type(composition.composition) is TemporalComposition:
        return begin_temporal_prediction(composition.composition,obs,specs,max_worlds=max_worlds)
    return begin_counterfactual_prediction(composition.account,{c.name:v for c,v in obs.items()},
        tuple((label,{c.name:v for c,v in acts.items()},tuple(c.name for c in outs)) for label,acts,outs in specs),max_worlds=max_worlds)


def _relational_comparison_scope(compositions):
    if (type(compositions) is not tuple or not compositions or
            any(type(c) is not RelationalComposition for c in compositions) or
            len({c.account.id for c in compositions})!=len(compositions)):
        raise ValueError('distinct typed relational compositions required')
    if any(c.times!=compositions[0].times for c in compositions):
        raise ValueError('explicit common time order required for relational comparison')
    # Only public entity/time/variable coordinates qualify. Synthetic shared
    # background roots are deliberately not observation or action coordinates.
    public={}
    for c in compositions:
        for stage in c.stages:
            for variable in stage.account._domain_map:
                coord=RelationalCoordinate(stage.entity,stage.time,variable)
                name=c.coordinate(coord).name
                if name in public and public[name]!=coord:raise ValueError('relational coordinate collision')
                public[name]=coord
    return public


def _relational_comparison_assignment(public,mapping):
    if type(mapping) is not dict:raise ValueError('relational assignment mapping required')
    out={}
    for c,v in mapping.items():
        if type(c) is not RelationalCoordinate or public.get(c.temporal().name)!=c:
            raise ValueError('unknown public relational coordinate')
        out[c.temporal().name]=v
    return out


def _relational_comparison_scenarios(public,scenarios):
    if type(scenarios) is not tuple or not scenarios:raise ValueError('nonempty relational scenarios required')
    result=[];labels=set()
    for row in scenarios:
        if type(row) is not tuple or len(row)!=3:raise ValueError('relational scenario triple required')
        label,acts,outs=row
        if type(label) is not str or not label.strip() or label in labels:raise ValueError('unique relational scenario label required')
        if (type(outs) is not tuple or not outs or any(type(c) is not RelationalCoordinate or public.get(c.temporal().name)!=c for c in outs)
                or len(set(outs))!=len(outs)):
            raise ValueError('unique public relational outcome coordinates required')
        result.append((label,_relational_comparison_assignment(public,acts),tuple(c.temporal().name for c in outs)));labels.add(label)
    return tuple(result)


def begin_relational_rival_prediction(compositions,observations,scenarios,*,max_worlds=None,quantum=256):
    """Compare named public relational coordinates using the existing rival engine.

    Common entity/time labels are caller-qualified, not inferred equivalence.
    A coordinate absent from an individual rival remains a scope mismatch
    in that engine, rather than silently deleting an alternative account.
    """
    public=_relational_comparison_scope(compositions)
    if len(compositions)<2:raise ValueError('at least two relational rivals required')
    return begin_rival_prediction(tuple(c.account for c in compositions),_relational_comparison_assignment(public,observations),
        _relational_comparison_scenarios(public,scenarios),max_worlds=max_worlds,quantum=quantum)


def begin_relational_evidence_prediction(compositions,fabric,bindings,scenarios,*,routes=None,
                                         held_acknowledgement=None,max_worlds=None,quantum=256):
    """Use retained evidence, optional qualified alignment and existing search.

    Bindings must identify public relational variables with exactly the same
    entity and time. Context, unit, modes, provenance and unresolved evidence
    retain the structural owner's semantics. With alignment, held records
    require the incumbent explicit audit acknowledgement. The returned
    incumbent investigation can use its existing authenticated checkpoint API.
    No new source, entity-equivalence, causal or intervention authority.
    """
    public=_relational_comparison_scope(compositions)
    if (type(bindings) is not tuple or not bindings or any(type(b) is not StructuralEvidenceBinding for b in bindings)
            or len({b.variable for b in bindings})!=len(bindings)):
        raise ValueError('unique typed relational evidence bindings required')
    for b in bindings:
        coord=public.get(b.variable)
        if coord is None or b.entity!=coord.entity or b.at!=coord.time:
            raise ValueError('relational evidence coordinate mismatch')
    specs=_relational_comparison_scenarios(public,scenarios)
    if max_worlds is not None and (type(max_worlds) is not int or max_worlds<1):raise ValueError('positive max_worlds required')
    if type(quantum) is not int or quantum<1:raise ValueError('positive quantum required')
    rival=len(compositions)>1
    accounts=tuple(c.account for c in compositions) if rival else compositions[0].account
    if routes is not None:
        return begin_aligned_evidence_prediction(accounts,fabric,routes,bindings,specs,kind='RIVAL' if rival else 'STRUCTURAL',
            held_acknowledgement=held_acknowledgement,max_worlds=max_worlds,quantum=quantum)
    if held_acknowledgement is not None:raise ValueError('acknowledgement requires qualified alignment')
    if rival:return begin_evidence_rival_prediction(accounts,fabric,bindings,specs,max_worlds=max_worlds,quantum=quantum)
    return begin_evidence_counterfactual_prediction(accounts,fabric,bindings,specs,max_worlds=max_worlds)


@dataclass(frozen=True)
class RelationalMechanismSpecification:
    template_account_id: str
    unknown_targets: tuple
    domains: tuple
    parents: tuple
    fixed_equations: tuple


@dataclass(frozen=True)
class RelationalMechanismInvestigation:
    specification: RelationalMechanismSpecification
    investigation: EvidenceMechanismFamily


def relational_mechanism_specification(composition,unknown_targets):
    """Open only explicitly selected public equations of a declared template.

    The template's graph, domains, persistence and remaining equations are
    premises. Selected equation tables are discarded, not treated as data.
    A latent background root is never a learnable public equation.
    """
    public=_relational_comparison_scope((composition,))
    if (type(unknown_targets) is not tuple or not unknown_targets or
            any(type(c) is not RelationalCoordinate or public.get(c.temporal().name)!=c for c in unknown_targets) or
            len(set(unknown_targets))!=len(unknown_targets)):
        raise ValueError('unique public unknown mechanism targets required')
    if any((c.entity,c.variable) in composition.persistent for c in unknown_targets):
        raise ValueError('declared persistent identity is not an open mechanism target')
    names={c.temporal().name for c in unknown_targets};account=composition.account
    equations={e.target:e for e in account.equations}
    if not names<=set(equations):raise ValueError('unknown mechanism target must be endogenous')
    targets=tuple(public[v] for v in sorted(names))
    return RelationalMechanismSpecification(account.id,targets,account.domains,
        tuple((e.target,e.parents) for e in account.equations),tuple(e for e in account.equations if e.target not in names))


def _check_relational_mechanism_groups(public,case_groups):
    if (type(case_groups) is not tuple or not case_groups or any(type(g) is not tuple or not g or
            any(type(r) is not EvidenceMechanismRegime for r in g) for g in case_groups)):
        raise ValueError('typed relational evidence regime groups required')
    for group in case_groups:
        for regime in group:
            for b in regime.bindings:
                c=public.get(b.variable)
                if c is None or b.entity!=c.entity or b.at!=c.time:raise ValueError('relational mechanism evidence coordinate mismatch')
            if any(v not in public for v,_ in regime.interventions):raise ValueError('unknown public relational intervention coordinate')


def begin_relational_mechanism_family(name,composition,unknown_targets,fabric,case_groups,*,routes=None,held_acknowledgement=None,workspace=None):
    spec=relational_mechanism_specification(composition,unknown_targets)
    _check_relational_mechanism_groups(_relational_comparison_scope((composition,)),case_groups)
    domains=tuple((v,tuple(CanonicalValue(x) for x in d)) for v,d in spec.domains)
    result=begin_evidence_mechanism_family(name,domains,spec.parents,fabric,case_groups,routes=routes,
        held_acknowledgement=held_acknowledgement,workspace=workspace,fixed_equations=spec.fixed_equations)
    return RelationalMechanismInvestigation(spec,result)


def _check_relational_mechanism_investigation(result):
    if type(result) is not RelationalMechanismInvestigation or type(result.specification) is not RelationalMechanismSpecification or type(result.investigation) is not EvidenceMechanismFamily:
        raise ValueError('relational mechanism investigation required')
    spec=result.specification;inv=result.investigation
    if (inv.domains!=spec.domains or inv.parents!=spec.parents or inv.fixed_equations!=spec.fixed_equations):
        raise ValueError('relational mechanism premises changed')


_RELATIONAL_MECHANISM_SCHEMA='UNIVERSAL_RELATIONAL_MECHANISM_FAMILY@1'


def checkpoint_relational_mechanism_family(result,key):
    _check_relational_mechanism_investigation(result)
    return _pack_checkpoint(_RELATIONAL_MECHANISM_SCHEMA,{
        'trajectory_code':_checked_trajectory_source_pin(),'template':result.specification.template_account_id,
        'unknown':tuple(c.temporal().name for c in result.specification.unknown_targets),
        'nested':checkpoint_evidence_mechanism_family(result.investigation,key).hex()},key)


def restore_relational_mechanism_family(composition,fabric,checkpoint,key,*,routes=None):
    data=_unpack_checkpoint(_RELATIONAL_MECHANISM_SCHEMA,checkpoint,key)
    if data['trajectory_code']!=_checked_trajectory_source_pin():raise ValueError('relational mechanism source changed')
    public=_relational_comparison_scope((composition,))
    if composition.account.id!=data['template']:raise ValueError('relational mechanism template changed')
    if type(data['unknown']) is not list or any(type(v) is not str or v not in public for v in data['unknown']):
        raise ValueError('relational mechanism target scope changed')
    spec=relational_mechanism_specification(composition,tuple(public[v] for v in data['unknown']))
    if tuple(c.temporal().name for c in spec.unknown_targets)!=tuple(data['unknown']):raise ValueError('relational mechanism target order changed')
    inv=restore_evidence_mechanism_family(fabric,bytes.fromhex(data['nested']),key,routes=routes)
    _check_relational_mechanism_groups(public,inv.case_groups)
    result=RelationalMechanismInvestigation(spec,inv);_check_relational_mechanism_investigation(result)
    return result


@dataclass(frozen=True)
class SparseBitemporalWindowPressure:
    evaluation_event_time: str
    epistemic_knowledge_cut: str
    sparse_keys: tuple[str, ...]
    active_event_ids: tuple[str, ...]
    withheld_future_event_ids: tuple[str, ...]
    in_window_anchor_ids: tuple[str, ...]
    typed_gaps: tuple[tuple[str, str, str], ...]
    net_window_pressure_num: int
    net_window_pressure_den: int
    result_digest: str


def bind_bitemporal_sparse_window_pressure(
    *,
    dated_institutional_events: tuple[dict, ...],
    authorized_anchors: tuple[dict, ...],
    sparse_keys: tuple[str, ...],
    typed_gaps: tuple[tuple[str, str, str], ...],
    evaluation_event_time: str,
    epistemic_knowledge_cut: str,
    allow_heuristic_pressure: bool = False,
    allow_undocumented_interpolation: bool = False,
    deduce_from_orientation_shift_only: bool = False,
) -> SparseBitemporalWindowPressure:
    """Bind dated structural events, authorized anchors, sparse temporal keys, effective windows and typed gaps."""
    from fractions import Fraction as _Frac

    if type(allow_heuristic_pressure) is not bool or allow_heuristic_pressure:
        raise ValueError('heuristic temporal pressure is forbidden')
    if type(allow_undocumented_interpolation) is not bool or allow_undocumented_interpolation:
        raise ValueError('undocumented gap interpolation is forbidden')
    if type(deduce_from_orientation_shift_only) is not bool or deduce_from_orientation_shift_only:
        raise ValueError('orientation shift alone cannot create structural institutional change')
    if type(evaluation_event_time) is not str or not evaluation_event_time.strip():
        raise ValueError('evaluation_event_time required')
    if type(epistemic_knowledge_cut) is not str or not epistemic_knowledge_cut.strip():
        raise ValueError('epistemic_knowledge_cut required')
    if type(sparse_keys) is not tuple or not sparse_keys or any(type(k) is not str or not k.strip() for k in sparse_keys):
        raise ValueError('non-empty tuple of sparse_keys required')
    if type(dated_institutional_events) is not tuple or not dated_institutional_events:
        raise ValueError('dated_institutional_events tuple required')
    if type(authorized_anchors) is not tuple or not authorized_anchors:
        raise ValueError('authorized_anchors tuple required')

    ev_t = evaluation_event_time.strip()
    kn_t = epistemic_knowledge_cut.strip()

    active_ids = []
    withheld_ids = []
    for ev in dated_institutional_events:
        if type(ev) is not dict:
            raise ValueError('each structural event must be a dict')
        eid = str(ev.get('event_id') or '').strip()
        eff = str(ev.get('effective_time') or '').strip()
        kno = str(ev.get('known_at_time') or '').strip()
        exp = ev.get('expiry_time')
        prov = ev.get('provenance_id')
        if not eid or not eff or not kno or type(prov) is not str or not prov.strip():
            raise ValueError('structural event requires event_id, effective_time, known_at_time, provenance_id')
        if kno > kn_t:
            withheld_ids.append(eid)
            continue
        if eff <= ev_t and (exp is None or ev_t < str(exp).strip()):
            active_ids.append(eid)

    in_win_anchors = []
    total_p = _Frac(0, 1)
    for anc in authorized_anchors:
        if type(anc) is not dict or anc.get('equivalence_authorized') is not True:
            raise ValueError('all anchors require explicit equivalence_authorized=True')
        aid = str(anc.get('anchor_id') or '').strip()
        ws = str(anc.get('window_start') or '').strip()
        we = str(anc.get('window_end') or '').strip()
        ak = str(anc.get('known_at_time') or '').strip()
        num = anc.get('pressure_num')
        den = anc.get('pressure_den')
        if not aid or not ws or not we or not ak or ws >= we or type(num) is not int or type(den) is not int or den <= 0:
            raise ValueError('invalid anchor specification')
        if ak > kn_t:
            continue
        if ws <= ev_t < we:
            in_win_anchors.append(aid)
            total_p += _Frac(num, den)

    if not active_ids:
        total_p = _Frac(0, 1)

    norm_gaps = []
    for g in typed_gaps:
        if type(g) is not tuple or len(g) != 3 or any(type(x) is not str or not x.strip() for x in g):
            raise ValueError('typed gap must be (gap_start, gap_end, gap_kind)')
        if g[0].strip() >= g[1].strip():
            raise ValueError('typed gap start must precede end')
        norm_gaps.append((g[0].strip(), g[1].strip(), g[2].strip()))

    s_keys = tuple(sorted({k.strip() for k in sparse_keys}))
    a_ids = tuple(sorted(active_ids))
    w_ids = tuple(sorted(withheld_ids))
    anch_ids = tuple(sorted(in_win_anchors))
    g_tup = tuple(sorted(norm_gaps))
    payload = {
        'ev_t': ev_t,
        'kn_t': kn_t,
        'keys': s_keys,
        'active': a_ids,
        'withheld': w_ids,
        'anchors': anch_ids,
        'gaps': g_tup,
        'p_num': total_p.numerator,
        'p_den': total_p.denominator,
    }
    res_hash = sha256(canonical(payload).encode('utf-8')).hexdigest()
    return SparseBitemporalWindowPressure(
        evaluation_event_time=ev_t,
        epistemic_knowledge_cut=kn_t,
        sparse_keys=s_keys,
        active_event_ids=a_ids,
        withheld_future_event_ids=w_ids,
        in_window_anchor_ids=anch_ids,
        typed_gaps=g_tup,
        net_window_pressure_num=total_p.numerator,
        net_window_pressure_den=total_p.denominator,
        result_digest=res_hash,
    )
