"""Read learned material/control constitutions through the existing recipient.
Actual retained owner remains responsible for source meaning and disclosure.
No empirical-to-material link is inferred, no world or person is issued.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C69_CONTROL_CONSTITUTION import Constitution, compose
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent, lineage_dependencies, fields
from C74_INTERPENETRATION import JoinIntent, compose as join_fields


@dataclass(frozen=True)
class RecipientIntent:
    constitution: Constitution | TerminalIntent | LineageTerminalIntent | JoinIntent
    role: str
    source_query: object
    source_receipt: object
    position: tuple
    activities: tuple[str, ...]
    crosswalk: str  # separately warranted modeled source-to-demand relation
    slice_ref: object
    prefix: tuple
    withdrawn: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    intent: RecipientIntent
    alternatives: tuple  # exact (recipe, gate rules, Field scope, Situated)
    axes: tuple
    positions: tuple
    meanings: tuple
    grade: str = 'MODELED_CONSTITUTION__EXTERNAL_ADMISSION_REQUIRED'
    origins: tuple = ()  # per-alternative historical support; never flatten joint local laws


@dataclass(frozen=True)
class C6Intent:
    prepared: Prepared
    entrance: str
    slot: str
    seed: int
    min_disclosure_cell_n: int = 2
    budget: int = 128
    packet_budget: int | None = None


@dataclass(frozen=True)
class RecipientCase:
    recipes: tuple
    rules: tuple
    field_scope: tuple
    empirical_state: str
    empirical_source: object
    law: tuple
    material: object
    usable_in_model: bool
    provision: object | None
    origins: tuple = ()


@dataclass(frozen=True)
class Reading:
    prepared: Prepared
    cases: tuple[RecipientCase, ...]
    grade: str = 'CONDITIONAL_RETAINED_SOURCE_AND_MODELED_MATERIAL_SUPPORT'
    selected: None = None
    route_probability: None = None
    actor_state_transition: None = None


def _constitution_dependencies(c):
    m=c.material; p=m.premise; s=c.schedule
    return (c,m,p,*p.resources,*p.domains,*m.evidence,s,*s.opportunities,
            *(x for b in c.gates for x in (b,b.discovery,b.discovery.premise,*b.discovery.decisions)),
            *(x for m in c.filings for x in (m,*m.filings)),*(x for q in c.reforms for x in (q,q.filing)))


def _terminal_dependencies(t):
    derived=()
    if t.derivation is not None:
        from C93_SITUATED_OPPORTUNITIES import dependencies
        derived=dependencies(t.derivation)
    if type(t) is LineageTerminalIntent:return (*lineage_dependencies(t),*_constitution_dependencies(t.constitution),*derived)
    f=t.formation;h=f.intent
    return (t,f,h,*derived,*_constitution_dependencies(t.constitution),
            *(x for c in h.continuities for x in (c,*(g for kind in ('resources','accounts','practices','gates','controllers') for g in getattr(c,kind)))),
            *(x for e in h.epochs for x in (e,e.material,*e.material.resources,*e.material.domains,*e.ledgers,
                *(v for g in e.gates for v in (g,g.premise,*g.decisions)))))


def _dependencies(intent):
    root=intent.constitution
    if type(root) is Constitution:return (intent,*_constitution_dependencies(root))
    if type(root) in (TerminalIntent,LineageTerminalIntent):return (intent,*_terminal_dependencies(root))
    if type(root) is JoinIntent:
        from C89_JOINT_HISTORY_DISCOVERY import relation_dependencies
        return (intent,root,*root.conjunctions,*relation_dependencies(root.historical_compatibility),*(x for c in root.components
                for x in (c,c.identities,*_terminal_dependencies(c.terminal))))
    raise DiscoveryHold('unknown recipient constitutive root')


def _root_fields(root,admitted,limits):
    # Use existing historical and interpenetration owners. Joined origins are
    # kept as scope-indexed local histories, not a synthetic flat recipe law.
    def controllers(c):
        return ({v for b in c.gates for v in b.discovery.premise.actors}|
                {v for o in c.schedule.opportunities for v in o.veto})
    if type(root) is Constitution:
        f=compose(root,admitted=admitted,**limits)
        if f.state!='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS':
            raise DiscoveryHold('no complete compatible material-control family')
        return tuple((c.field,c.recipes,c.rules,()) for c in f.cases),controllers(root)
    if type(root) in (TerminalIntent,LineageTerminalIntent):
        return tuple((c.field,c.recipes,c.rules,((c.field.scope,h),))
                     for c,h in fields(root,admitted=admitted,**limits)),controllers(root.constitution)
    if type(root) is JoinIntent:
        f=join_fields(root,admitted=admitted,**limits)
        if f.state!='COMPLETE_BOUNDED_INTERPENETRATION':
            raise DiscoveryHold('no complete compatible interpenetrating family')
        control=set()
        for c in root.components:
            mapping=dict(c.identities.parties)
            control.update(mapping[v] for v in controllers(c.terminal.constitution))
        return tuple((c.field,(),(),c.origins) for c in f.cases),control
    raise DiscoveryHold('unknown recipient constitutive root')


def _prepare(study, finding, intent, admitted, limits, *, root_reader=None):
    from mastra import recipient as r
    if (type(intent) is not RecipientIntent or intent not in admitted
            or not intent.role or not intent.crosswalk or not intent.warrant
            or not intent.activities or len(set(intent.activities))!=len(intent.activities)
            or type(intent.position) is not tuple or type(intent.prefix) is not tuple
            or len(set(intent.withdrawn))!=len(intent.withdrawn)):
        raise DiscoveryHold('unadmitted constitution recipient intent')
    calls=study.calls
    if any(x not in admitted for x in _dependencies(intent)):
        raise DiscoveryHold('revoked material or control dependency')
    _,q=r._resolve(study,finding)
    axes=tuple(finding.question.axes); positions=tuple(study.positions)
    if (intent.source_query!=q.ref or intent.source_receipt!=finding.receipt.ref
            or len(intent.position)!=len(study.positions)
            or len(intent.prefix)>len(axes)-len(study.positions)):
        raise DiscoveryHold('changed retained source or position scope')
    meanings=tuple((k,study.refs[k],study.meanings[k]) for k in axes)
    family,controls=(root_reader or _root_fields)(intent.constitution,admitted,limits)
    if not family or len({field.scope for field,_,_,_ in family})!=len(family):
        raise DiscoveryHold('empty or aliased recipient constitution')
    if not set(intent.withdrawn)<=controls:
        raise DiscoveryHold('unbound independent controller')
    rows=[]; cases=[]; origins=[]
    for field,recipes,rules,history in family:
        if (not set(intent.activities)<=field.rules.keys()
                or not any(intent.role in field.rules[k].parties for k in intent.activities)):
            raise DiscoveryHold('unbound modeled role, demand or independent controller')
        request=r.Situated(intent.role,field.scope,q.ref,intent.crosswalk,intent.position,intent.activities)
        rows.append((recipes,rules,field.scope,request));cases.append((field,request));origins.append(history)
    r._resolve(study,finding)
    if (calls!=study.calls or positions!=tuple(study.positions)
            or meanings!=tuple((k,study.refs[k],study.meanings[k]) for k in axes)
            or any(x not in admitted for x in _dependencies(intent))):
        raise DiscoveryHold('retained source or interpretation changed during constitution preparation')
    return Prepared(intent,tuple(rows),axes,positions,meanings,origins=tuple(origins) if any(origins) else ()),tuple(cases)


def prepare(study,finding,intent,*,admitted,**limits):
    """Derived operand only; caller must independently admit exact prepared object."""
    return _prepare(study,finding,intent,admitted,limits)[0]


def prepare_many(study,finding,intents,*,admitted,**limits):
    """Prepare a bounded family without rebuilding identical live roots.

    Only this invocation shares preparation fields, by root object identity.
    Each intent retains its own authorization, source and meaning checks.
    No fields or solver state escape, and read still reconstructs independently.
    """
    from mastra import recipient as r
    intents=tuple(intents)
    if not intents:return ()
    calls=study.calls
    roots={}
    def root_reader(root,admission,bounds):
        key=id(root)
        if key not in roots:
            roots[key]=(root,_root_fields(root,admission,bounds))
        return roots[key][1]
    results=tuple(_prepare(study,finding,i,admitted,limits,root_reader=root_reader)[0]
                  for i in intents)
    r._resolve(study,finding)
    if (study.calls!=calls or any(p.positions!=tuple(study.positions)
            or p.meanings!=tuple((k,study.refs[k],study.meanings[k]) for k in p.axes)
            or any(x not in admitted for x in _dependencies(p.intent)) for p in results)):
        raise DiscoveryHold('source or admission changed during recipient family preparation')
    return results


def read(study,finding,prepared,*,admitted,c6=None,**limits):
    """Rebuild from independently warranted evidence, then one actual shared read.
    Never consume caller-supplied fields, cached solver state or prior C6 output.
    """
    return _read(study,finding,prepared,admitted=admitted,c6=c6,limits=limits)


def _read(study,finding,prepared,*,admitted,c6,limits,family_envelope=None):
    from mastra import recipient as r
    if type(prepared) is not Prepared or prepared not in admitted:
        raise DiscoveryHold('independent prepared constitution admission required')
    if c6 is not None and (type(c6) is not C6Intent or c6 not in admitted or c6.prepared!=prepared):
        raise DiscoveryHold('unadmitted C6 intent')
    calls=study.calls
    actual,cases=_prepare(study,finding,prepared.intent,admitted,limits)
    if actual!=prepared:
        raise DiscoveryHold('changed prepared constitutive family or source meaning')
    p=prepared.intent
    answers=r.refine_many(study,finding,cases,slice_ref=p.slice_ref,prefix=p.prefix,withdrawn=p.withdrawn)
    if len(answers)!=len(cases): raise DiscoveryHold('incomplete incumbent recipient answer')
    refs=[]
    for (field,request),a in zip(cases,answers):
        supported=a['empirical_state'] in ('OBSERVED','CONDITIONAL_SOURCE_SUPPORT')
        if (a['request']!=request or a['material'].scope!=field.scope or a['base']!=p.slice_ref
                or a['prefix']!=p.prefix or a['selection'] is not None or a['route_probability'] is not None
                or a['usable_in_model']!=(supported and a['material'].state=='FEASIBLE')):
            raise DiscoveryHold('changed or issuing incumbent recipient answer')
        refs.append((a['source'],a['base'],a['empirical_state'],a['source_full_case_law']))
    if any(x!=refs[0] for x in refs):
        raise DiscoveryHold('material hypothesis changed independent empirical support')
    provisions=(None,)*len(cases)
    if c6 is not None:
        from c6_provisions import _from_refined
        # Existing private owner helper accepts only live same-operation answers.
        provisions=_from_refined(study,finding,cases,answers,entrance=c6.entrance,slot=c6.slot,
            seed=c6.seed,prefix=p.prefix,min_disclosure_cell_n=c6.min_disclosure_cell_n,
            budget=c6.budget,packet_budget=c6.packet_budget,
            **({} if family_envelope is None else {'_family_envelope':family_envelope}))
        if (len(provisions)!=len(cases) or any(v.request!=a['request'] or v.material!=a['material']
                or v.source!=a['source'] or v.empirical_state!=a['empirical_state']
                for a,v in zip(answers,provisions))):
            raise DiscoveryHold('changed C6 provision correspondence')
    r._resolve(study,finding)
    if (study.calls!=calls or prepared not in admitted or p not in admitted
            or (c6 is not None and c6 not in admitted)
            or prepared.positions!=tuple(study.positions)
            or any(x not in admitted for x in _dependencies(p))
            or prepared.meanings!=tuple((k,study.refs[k],study.meanings[k]) for k in prepared.axes)):
        raise DiscoveryHold('source or admission changed during recipient reading')
    histories=prepared.origins or ((),)*len(cases)
    return Reading(prepared,tuple(RecipientCase(recipes,rules,scope,a['empirical_state'],a['source'],
        a['source_full_case_law'],a['material'],a['usable_in_model'],v,h)
        for (recipes,rules,scope,_),a,v,h in zip(prepared.alternatives,answers,provisions,histories)))
