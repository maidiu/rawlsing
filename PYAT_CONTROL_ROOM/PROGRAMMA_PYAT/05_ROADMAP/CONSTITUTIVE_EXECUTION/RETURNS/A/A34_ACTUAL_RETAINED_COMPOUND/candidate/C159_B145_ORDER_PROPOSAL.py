"""Carry operational conceptual definitions, never their empirical warrant.

B85 provides the explicit role/state correspondence. B140 still compiles
and tests the expanded local rivals. This module conserves named abstractions
and their exact use across that same operation, with independent diagnostics.
"""
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import digest,_event,_object,compile_rivals
from B144_CONCEPTUAL_ABSTRACTION import normalize,evaluate


def source_packet(history,rivals,reason):
    out=dict(rivals=rivals,reason=reason);ids=[r['id'] for r in rivals]
    for record in reversed(history):
        p=record.get('proposal') or {}
        if [r['id'] for r in p.get('rivals',())]==ids and p.get('concepts'):
            out.update(concepts=p['concepts'],concept_uses=p['concept_uses']);break
    return out


def _expanded(ref,definition,domains):
    _object(ref,('concept','states'))
    classes={r['name']:r['cells'] for r in definition['classes']}
    states=ref['states']
    if (type(states) is not list or not states or any(type(s) is not str or s not in classes for s in states)
            or len(set(states))!=len(states)):
        raise Held('unbound historical conceptual states')
    return _event(dict(axes=definition['axes'],cells=[c for s in states for c in classes[s]]),domains)


def rebind(proposal,raw,compiled,source_domains,local_domains,axes,states,ground,*,signals=None):
    """Keep full definitions only where their explicit role map covers them.

    An unmapped diagnostic axis or target-role naming collision holds the
    named abstraction, not the already translated expanded rival claims.
    No empirical diagnostic is imported. Recompile and compare exact claims.
    """
    definitions=proposal.get('concepts',[]);uses=proposal.get('concept_uses',[])
    if not definitions:
        if uses:raise Held('unbound historical conceptual use')
        return compiled
    from B144_CONCEPTUAL_ABSTRACTION import MAX_CONCEPTS
    if type(definitions) is not list or not 1<=len(definitions)<=MAX_CONCEPTS or type(uses) is not list:
        raise Held('invalid historical conceptual vocabulary')
    source={};local={};dispositions=[]
    for value in definitions:
        d=normalize(value,source_domains);name=d['name']
        if d!=value or name in source:raise Held('changed historical concept definition')
        source[name]=d;required=d['axes']+d['audit_targets']+d['audit_contexts']
        missing=[a for a in required if a not in axes]
        row=dict(name=name,source_definition=digest(d))
        if missing:
            dispositions.append(dict(row,status='HELD_UNMAPPED_CONCEPT_ROLES',unmapped_roles=missing));continue
        if name in local_domains:
            dispositions.append(dict(row,status='HELD_TARGET_ROLE_NAME_COLLISION'));continue
        mapped=dict(d,axes=[axes[a] for a in d['axes']],
            classes=[dict(name=c['name'],cells=[[states[a][s] for a,s in zip(d['axes'],r)] for r in c['cells']]) for c in d['classes']],
            audit_targets=[axes[a] for a in d['audit_targets']],audit_contexts=[axes[a] for a in d['audit_contexts']])
        local[name]=normalize(mapped,local_domains)
        dispositions.append(dict(row,status='REBOUND_CONJECTURAL_DEFINITION',local_definition=digest(local[name])))
    byid={r['id']:r for r in proposal['rivals']};refs={};seen=set()
    for u in uses:
        _object(u,('rival_id','claims'));rid=u['rival_id']
        if rid not in byid or rid in refs or type(u['claims']) is not list or not u['claims']:
            raise Held('unbound historical conceptual rival')
        claims={digest(c):c for c in byid[rid]['claims']};refs[rid]={}
        for ref in u['claims']:
            _object(ref,('claim','event','given'));key=ref['claim']
            if key not in claims or key in refs[rid] or (ref['event'] is None and ref['given'] is None):
                raise Held('unbound historical conceptual claim')
            refs[rid][key]=ref
            for field in ('event','given'):
                v=ref[field]
                if v is None:continue
                if type(v) is not dict or v.get('concept') not in source:
                    raise Held('unbound historical conceptual definition')
                name=v['concept'];seen.add(name)
                if _expanded(v,source[name],source_domains)!=claims[key][field]:
                    raise Held('historical concept does not reproduce expanded claim')
    if seen!=set(source):raise Held('unreferenced historical conceptual definition')
    if len(proposal['rivals'])!=len(raw) or len(raw)!=len(compiled['rivals']):
        raise Held('transport rival coverage changed')
    out=[]
    for original,r in zip(proposal['rivals'],raw):
        claims=[]
        if len(original['claims'])!=len(r['claims']):raise Held('transport claim coverage changed')
        pairs=list(zip(original['claims'],r['claims']))
        if signals is not None:
            # Same-context exact replay must recover the original concept-use
            # order, which can differ from B125's sorted expanded claims.
            order={k:i for i,k in enumerate(refs.get(original['id'],{}))}
            pairs.sort(key=lambda cm:order.get(digest(cm[0]),len(order)))
        for c,m in pairs:
            m=dict(m);ref=refs.get(original['id'],{}).get(digest(c))
            if ref:
                for field in ('event','given'):
                    v=ref[field]
                    if v is not None and v['concept'] in local:m[field]=v
            claims.append(m)
        out.append(dict(r,claims=claims))
    if local:
        packet=dict(rivals=out,reason=proposal['reason'],concepts=list(local.values()))
        rebound=compile_rivals(packet,local_domains,[ground] if signals is None else signals)
        if rebound['rivals']!=compiled['rivals']:
            raise Held('transported concept changed expanded rival consequences')
    else:rebound=compiled
    return dict(rebound,concept_transfer=dict(source_definitions=digest(definitions),
        dispositions=dispositions,grade='EXPLICIT_CONCEPT_CORRESPONDENCE_NOT_LOCAL_EMPIRICAL_WARRANT'))


def aligned_diagnostics(definitions,domains,roles,table,pin):
    """B129 descriptive diagnostics on a separately retained aligned table."""
    reports=[]
    for d in definitions:
        missing=[a for a in d['axes']+d['audit_targets']+d['audit_contexts'] if a not in roles]
        if missing:
            reports.append(dict(status='HELD_UNMAPPED_CONCEPT_ROLES',definition_digest=digest(d),unmapped_roles=missing));continue
        try:r=evaluate(d,domains,roles,table.items())
        except ValueError as e:
            if str(e) not in ('concept cell bound exceeded','concept comparison bound exceeded'):raise
            reports.append(dict(status='HELD_CONCEPT_DIAGNOSTIC_BUDGET',definition_digest=digest(d),reason=str(e)));continue
        reports.append(dict(r,receipt=digest(pin)))
    return reports
