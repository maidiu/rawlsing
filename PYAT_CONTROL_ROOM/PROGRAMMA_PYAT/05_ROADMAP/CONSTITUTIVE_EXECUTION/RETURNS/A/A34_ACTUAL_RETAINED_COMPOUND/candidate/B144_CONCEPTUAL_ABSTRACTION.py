"""Bounded conceptual construction over exact incumbent nominal roles.

A partition is a model conjecture, not a survey meaning or empirical law.
Expand its events into the existing compiler; audit internal heterogeneity
using the B55 descriptive fracture operation on actual retained counts.
"""
from itertools import product
from math import prod

MAX_CONCEPTS=8
MAX_CELLS=256
MAX_CLASSES=16
MAX_CLAUSES=32

CONTRACT=dict(optional_packet_key='concepts',
    definition=dict(name='new conceptual term',meaning='provisional relational definition',
        axes=['existing role'],classes=[dict(name='conceptual state',
            where=[{'existing role':['exact response string']}])],
        audit_targets=['different existing role'],audit_contexts=[]),
    event_or_given=dict(concept='new conceptual term',states=['conceptual state']),
    rules='Use 2–16 disjoint classes covering the complete declared role-state product, including unsupported cells. Each where clause is a conjunction of exact role-state sets; a list is a disjunction. Explicit cells may replace where. All definitions must be used in a claim. Audit roles must be distinct from defining roles. These are proposed abstractions, not newly observed variables or causal warrants.')


def _axes(raw,domains,*,empty=False):
    if (type(raw) is not list or (not raw and not empty) or len(raw)>8
            or any(type(a) is not str or a not in domains for a in raw)
            or len(set(raw))!=len(raw)):
        raise ValueError('exact distinct conceptual roles required')
    return tuple(raw)


def normalize(definition,domains):
    from B125_SEMANTIC_ORIGINATION import _object,_text,_event
    _object(definition,('name','meaning','axes','classes','audit_targets','audit_contexts'))
    name=_text(definition['name'],80);meaning=_text(definition['meaning'],1000)
    if name in domains:raise ValueError('concept must not replace an incumbent role')
    axes=_axes(definition['axes'],domains);canonical=tuple(sorted(axes))
    targets=_axes(definition['audit_targets'],domains)
    contexts=_axes(definition['audit_contexts'],domains,empty=True)
    roles=axes+targets+contexts
    if len(roles)>10 or len(set(roles))!=len(roles):
        raise ValueError('disjoint bounded concept diagnostic roles required')
    if prod(len(domains[a]) for a in axes)>MAX_CELLS:
        raise ValueError('concept universe exceeds exact event cap')
    universe=set(product(*(domains[a] for a in canonical)))
    classes=definition['classes']
    if type(classes) is not list or not 2<=len(classes)<=MAX_CLASSES:
        raise ValueError('bounded distinct conceptual classes required')
    names=set();covered=set();out=[]
    for row in classes:
        if type(row) is not dict or set(row) not in ({'name','cells'},{'name','where'}):
            raise ValueError('one exact conceptual class representation required')
        label=_text(row['name'],80)
        if label in names:raise ValueError('duplicate conceptual state')
        names.add(label)
        if 'cells' in row:
            event=_event(dict(axes=list(axes),cells=row['cells']),domains)
            cells=set(map(tuple,event['cells']))
        else:
            clauses=row['where']
            if type(clauses) is not list or not 1<=len(clauses)<=MAX_CLAUSES:
                raise ValueError('bounded nonempty conceptual disjunction required')
            cells=set()
            for clause in clauses:
                if type(clause) is not dict or not clause or not set(clause)<=set(axes):
                    raise ValueError('unbound conceptual condition')
                allowed={}
                for a,states in clause.items():
                    if (type(states) is not list or not states
                            or any(type(s) is not str or s not in domains[a] for s in states)
                            or len(set(states))!=len(states)):
                        raise ValueError('unbound conceptual response')
                    allowed[a]=set(states)
                cells.update(r for r in universe if all(r[canonical.index(a)] in s for a,s in allowed.items()))
        if not cells or covered.intersection(cells):
            raise ValueError('conceptual classes overlap or are empty')
        covered.update(cells);out.append(dict(name=label,cells=[list(r) for r in sorted(cells)]))
    if covered!=universe:
        raise ValueError('concept must classify entire declared domain, not only observations')
    return dict(name=name,meaning=meaning,axes=list(canonical),classes=sorted(out,key=lambda r:r['name']),
        audit_targets=list(targets),audit_contexts=list(contexts))


def compile_concepts(packet,domains,signals,compiler,*,cap=8,claim_cap=24):
    from B125_SEMANTIC_ORIGINATION import _object,_event,_prob,digest
    _object(packet,('rivals','reason','concepts'))
    definitions=packet['concepts']
    if type(definitions) is not list or not 1<=len(definitions)<=MAX_CONCEPTS:
        raise ValueError('bounded nonempty conceptual vocabulary required')
    defs={}
    for raw in definitions:
        d=normalize(raw,domains)
        if d['name'] in defs:raise ValueError('duplicate conceptual term')
        defs[d['name']]=d
    used=set();references=[];expanded=[];count=0
    def event(value,*,empty=False):
        if type(value) is dict and 'concept' in value:
            _object(value,('concept','states'))
            name,states=value['concept'],value['states']
            if type(name) is not str or name not in defs or type(states) is not list or not states:
                raise ValueError('unbound conceptual event')
            d=defs[name];classes={r['name']:r['cells'] for r in d['classes']}
            if any(type(s) is not str or s not in classes for s in states) or len(set(states))!=len(states):
                raise ValueError('unbound or duplicate conceptual state in event')
            used.add(name)
            return _event(dict(axes=d['axes'],cells=[c for s in states for c in classes[s]]),domains),dict(concept=name,states=sorted(states))
        return _event(value,domains,empty=empty),None
    if type(packet['rivals']) is not list or len(packet['rivals'])>cap:
        raise ValueError('bounded rival vocabulary required')
    for r in packet['rivals']:
        _object(r,('name','account','grounds','claims','unmeasured'))
        if type(r['claims']) is not list:raise ValueError('testable consequences required')
        claims=[];refs=[]
        for c in r['claims']:
            count+=1
            if count>claim_cap:raise ValueError('claim budget exceeded')
            _object(c,('event','given','lo','hi','min_n'))
            e,er=event(c['event']);g,gr=event(c['given'],empty=True)
            claim=dict(c,event=e,given=g);claims.append(claim)
            if er is not None or gr is not None:
                canonical=dict(claim,lo=_prob(c['lo']),hi=_prob(c['hi']))
                refs.append(dict(claim=digest(canonical),event=er,given=gr))
        expanded.append(dict(r,claims=claims));references.append(refs)
    if used!=set(defs):raise ValueError('unused conceptual definition')
    compiled=compiler(dict(rivals=expanded,reason=packet['reason']),domains,signals,cap=cap,claim_cap=claim_cap)
    return dict(compiled,concepts=sorted(defs.values(),key=lambda d:d['name']),
        concept_uses=[dict(rival_id=r['id'],claims=refs) for r,refs in zip(compiled['rivals'],references) if refs],
        concept_grade='PROPOSED_FINITE_ABSTRACTIONS_NOT_NEW_MEASURED_ROLES')


def matching_proposal(history,rivals):
    """Latest explicit proposal for the exact family, including plain revisions.

    Declines do not erase active concepts. An explicit replacement with the
    same operational rivals but no named concept does supersede old metadata.
    """
    from mastra.families import Held
    if not rivals:return None
    ids=[r['id'] for r in rivals]
    fields={'concepts','concept_uses','concept_grade'}
    for record in reversed(history):
        p=record.get('proposal') or {}
        if [r['id'] for r in p.get('rivals',())]!=ids:continue
        if p['rivals']!=rivals:raise Held('changed historical rival identity')
        present=fields.intersection(p)
        if present and (present!=fields or not p['concepts'] or not p['concept_uses']
                or p['concept_grade']!='PROPOSED_FINITE_ABSTRACTIONS_NOT_NEW_MEASURED_ROLES'):
            raise Held('changed historical conceptual packet')
        return p
    return None


def prior_definitions(history,rivals):
    p=matching_proposal(history,rivals)
    return p.get('concepts',[]) if p is not None else []


def evaluate(definition,domains,panel,rows,*,max_cells=4096,max_comparisons=4096):
    """Actual count-frame diagnostics of composite cells, via the B55 kernel."""
    from B55_CONCEPT_FRACTURES import fracture
    from B125_SEMANTIC_ORIGINATION import digest
    d=normalize(definition,domains)
    axes=tuple(d['axes']);targets=tuple(d['audit_targets']);contexts=tuple(d['audit_contexts'])
    scope=axes+targets+contexts;panel=tuple(panel)
    if not set(scope)<=set(panel):raise ValueError('diagnostic joint not retained')
    synthetic='__B144_COMPOSITE__'
    while synthetic in domains:synthetic+='_'  # never an incumbent role
    indices=tuple(panel.index(a) for a in scope)
    groups=tuple(tuple(map(tuple,r['cells'])) for r in d['classes'])
    declared={synthetic:tuple(product(*(domains[a] for a in axes))),
              **{a:domains[a] for a in targets+contexts}}
    projected=[]
    for row,n in rows:
        vals=tuple(row[i] for i in indices)
        projected.append(((vals[:len(axes)],*vals[len(axes):]),n))
    r=fracture(projected,(synthetic,*targets,*contexts),synthetic,targets,contexts,declared,groups,
        max_cells=max_cells,max_comparisons=max_comparisons)
    examples=sorted(r.fractures,key=lambda f:(f.joint_tv,min(f.n_left,f.n_right)),reverse=True)[:8]
    return dict(status='OBSERVED_DESCRIPTIVE_CONCEPT_REFINEMENT_NOT_SEMANTIC_AUTHORITY',
        concept=d['name'],definition_digest=digest(d),scope=list(scope),cases=r.cases,
        fracture_count=len(r.fractures),unresolved_pair_count=len(r.unresolved_pairs),
        examples=[dict(left=list(f.left),right=list(f.right),context=list(f.context),
            n_left=f.n_left,n_right=f.n_right,joint_tv=str(f.joint_tv)) for f in examples],
        suggested_refinement=[[list(c) for c in g] for g in r.proposed],
        complete_cells=[list(c) for c in r.complete_states],excess_brier=str(r.excess_brier),
        profile_digest=digest(r))


def diagnose(study,cut,definitions,*,max_cells=4096):
    """Read only an actual retained joint. Held scopes never become observations."""
    from B125_SEMANTIC_ORIGINATION import read_cut,digest
    from mastra.families import Held
    if not definitions:return []
    if len(definitions)>MAX_CONCEPTS:raise Held('concept diagnostic vocabulary cap')
    calls=study.calls;cache={};out=[]
    for raw in definitions:
        try:d=normalize(raw,cut['domains'])
        except ValueError as e:
            out.append(dict(status='HELD_CONCEPT_DEFINITION_NOT_CURRENT',
                definition_digest=digest(raw),reason=str(e)));continue
        scope=d['axes']+d['audit_targets']+d['audit_contexts']
        base=dict(concept=d['name'],definition_digest=digest(d),scope=scope)
        panel=next((p for p in study.panels if set(scope)<=set(p)),None)
        if panel is None:
            out.append(dict(base,status='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'));continue
        if panel not in cache:cache[panel]=study._scientific_panel(panel)
        pin,rows=cache[panel]
        try:r=evaluate(d,cut['domains'],panel,rows,max_cells=max_cells)
        except ValueError as e:
            if str(e) not in ('concept cell bound exceeded','concept comparison bound exceeded'):raise
            out.append(dict(base,status='HELD_CONCEPT_DIAGNOSTIC_BUDGET',reason=str(e)));continue
        out.append(dict(r,panel=list(panel),receipt=digest(pin)))
    if read_cut(study)['cut']!=cut['cut'] or study.calls!=calls:
        raise Held('changed retained concept diagnostic grounds')
    return out


def annotate(signal,study,cut,history,rivals,*,max_cells):
    from B125_SEMANTIC_ORIGINATION import digest
    definitions=prior_definitions(history,rivals)
    if not definitions:return signal
    result=dict(signal,conceptual_definitions=definitions,
        conceptual_diagnostics=diagnose(study,cut,definitions,max_cells=max_cells))
    result.pop('id');result['id']=digest((cut['cut'],result))
    return result
