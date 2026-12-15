"""C30: one joined material/history/science reader, not a new solver.

C26-29 construct and transport admitted operands; MASTRA Field, reach and
challenge_links compute their effects. The output is a hypothetical scenario
and compatible histories, never a measured joint, selected history or actor.
"""
from dataclasses import dataclass, replace, asdict
from hashlib import sha256
from json import dumps
from C27_JOINED_HISTORY import translate as history_plan, DerivedHistory
from C29_HYPOTHESIS_IDENTITY import materialize as revision_plan, explain


@dataclass(frozen=True)
class Joined:
    history: DerivedHistory
    revision: object

    @property
    def field(self):
        return self.history.field

    @property
    def correspondence(self):
        return self.revision.correspondence


def assemble(study, fields, premise, histories, models, *, admitted, equivalences=()):
    """Build one solver Field, not independently reconstructed local worlds.

    Existing C29 uses C28/C26; C27 translates history on the same material
    plan. The two plans must agree exactly before binding derived operands.
    """
    from mastra.field import Record
    from exposure import Exposure
    fields, models = tuple(fields), tuple(models)
    histories = tuple((r, tuple(c)) for r,c in histories)
    admitted = frozenset(admitted)
    if any((r is not None and type(r) is not Record) or any(type(x) is not Exposure for x in c)
           for r,c in histories):
        raise ValueError('actual owner operands required')
    h = history_plan(fields, premise, histories, admitted=admitted)
    j = revision_plan(study, fields, premise, models, admitted=admitted, equivalences=equivalences)
    if j.joined.plan.material != h.material:
        raise ValueError('history and participation material plans differ')
    f = j.joined.field
    def digest(body): return sha256(dumps(body,sort_keys=True).encode()).hexdigest()
    source = digest((asdict(premise),h.origins,h.through,h.decisions))
    record = Record(f.scope,h.through,h.decisions,source)
    claims = tuple(Exposure(f.scope,x.key,x.role,x.paths,digest((source,asdict(x)))) for x in h.exposures)
    return Joined(DerivedHistory(h,f,record,claims),j)


@dataclass(frozen=True)
class Alternative:
    scope: tuple
    prefix: object
    exposures: tuple
    historical_support: object
    historical_grade: str
    material: tuple
    prospective: tuple


@dataclass(frozen=True)
class Reading:
    root_scope: tuple
    record: object
    historical_support: object
    revisions: object
    alternatives: tuple[Alternative,...]
    grade: str = 'HYPOTHETICAL_SHARED_HISTORY_AND_COHORT_SUPPORT'


def read(study, joined, demands, *, minimum, admitted, offers=(), interventions=((),),
         history_budget=128, budget=128, cell_budget=65536, _recipient=None):
    """One admitted joined scenario, actual owner computations.

    Recorded-practice compatibility and prospective demand are different
    questions. A false prospective demand cannot indict an observed history.
    Full material prefixes retained; a contradictory profile does not erase
    a materially possible history. No independent resampling per activity.
    """
    from mastra.participation import reach, challenge_links
    from mastra.families import Held
    from exposure import validate_exposures, exposure_signature
    h, f, m = joined.history, joined.field, joined.correspondence
    admitted = frozenset(admitted)
    demands = {k:tuple(tuple(path) for path in paths) for k,paths in demands.items()}
    offers = tuple(tuple(q) for q in offers)
    interventions = tuple(tuple(w) for w in interventions)
    if (joined.revision.joined.field is not f or m.scope != f.scope or
            h.record not in admitted or m not in admitted or not h.record.decisions or
            not demands or type(minimum) is not int or not 1<=minimum<=len(demands) or
            not interventions or () not in interventions or len(set(interventions))!=len(interventions)):
        raise Held('unadmitted or mismatched joined inquiry')
    if any(not paths or any(not path or any(k not in f.rules or f.rules[k].at<=h.record.through
              for k in path) for path in paths) for paths in demands.values()):
        raise Held('prospective demand must follow the history cut')
    controllers = {v for a in f.rules.values() for v in a.veto}
    if any(set(w)-controllers for w in interventions):
        raise Held('unknown withdrawal controller')
    if h.exposures:
        validate_exposures(f,h.record,h.exposures,admitted,history_budget)
    extra_axes = ()
    if _recipient is not None:
        from compound_profile_recipient import _validate
        extra_axes = _validate(study, joined, _recipient, admitted)
    axes = tuple(dict.fromkeys((*[a for a,_,_ in m.axes], *extra_axes)))
    def snapshot():
        basis, domains, bounds = study.evidence()
        return (basis, tuple(sorted((a,tuple(v)) for a,v in domains.items())), tuple(bounds),
                tuple((a,study.refs[a],study.meanings[a]) for a in axes), getattr(study,'calls',None))
    before = snapshot()
    kw = dict(offers=offers,budget=budget,cell_budget=cell_budget)
    root = reach(study,f,m,{},minimum=0,record=h.record,admitted=admitted,**kw)
    revisions = None
    if root.conclusion == 'IMPOSSIBLE':
        revisions = explain(challenge_links(study,f,m,h.record,admitted=admitted,
                             budget=budget,cell_budget=cell_budget),joined.revision)
    worlds = f.prefixes(h.record,admitted=admitted,budget=history_budget)
    rows = []
    for world in worlds:
        if world.prefix.record != h.record or world.scope[:3]!=f.scope[:3]:
            raise Held('wrong derived history')
        bound = replace(m,scope=world.scope)
        # Rebind only the exact admitted observations under this hypothetical
        # restriction. This is an internal conditional operand, not issuance.
        child = replace(h.record,scope=world.scope)
        historical = (root if root.conclusion=='IMPOSSIBLE' else
            reach(study,world,bound,{},minimum=0,record=child,admitted=(child,),**kw))
        # A root/child impossible historical conjunction remains impossible
        # under prospective restriction; don't spend further solver calls.
        future = tuple((w,historical if historical.conclusion=='IMPOSSIBLE' else
                reach(study,world,bound,demands,minimum=minimum,withdrawn=w,**kw)) for w in interventions)
        material = tuple((w,world.capacity(demands,withdrawn=w)) for w in interventions)
        grade = 'INHERITED_ROOT_IMPOSSIBILITY' if historical is root else 'EXECUTED_CHILD_REACH'
        rows.append(Alternative(world.scope,world.prefix,
                      exposure_signature(h.exposures,world.prefix.occurred),historical,grade,material,future))
    research = Reading(f.scope,h.record,root,revisions,tuple(rows))
    result = research
    if _recipient is not None:
        from compound_profile_recipient import _provide
        result = _provide(study, joined, demands, minimum, interventions, kw,
                          worlds, research, _recipient)
    if before != snapshot():
        raise Held('retained family or interpretation changed during reading')
    return result
