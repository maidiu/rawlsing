"""Exact same-context recompilation for scientific/material consumers.

Reuse B125 and B145 reference validation. Historical metadata never grants
new evidence or material authority; diagnostic observations are read afresh.
"""
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import compile_rivals
from B145_CONCEPTUAL_TRANSPORT import rebind

BASE=('reason','rivals')
CONCEPT=('concepts','concept_uses','concept_grade')


def recompile(empirical,domains,signals):
    """Canonical exact compiled packet, excluding separately read diagnostics."""
    if type(empirical) is not dict or set(empirical) not in (set(BASE),set(BASE+CONCEPT)):
        raise Held('changed compiled scientific packet fields')
    raw=[{k:v for k,v in r.items() if k not in ('id','operational_signature')}
         for r in empirical['rivals']]
    plain=compile_rivals(dict(reason=empirical['reason'],rivals=raw),domains,signals)
    if plain['rivals']!=empirical['rivals']:
        raise Held('changed compiled scientific rival identity')
    if 'concepts' not in empirical:
        if plain!=empirical:raise Held('changed compiled scientific proposal')
        return plain
    if not empirical['concepts'] or not empirical['concept_uses']:
        raise Held('missing compiled conceptual definition or use')
    axes={a:a for a in domains};states={a:{v:v for v in d} for a,d in domains.items()}
    rebound=rebind(empirical,raw,plain,domains,domains,axes,states,None,signals=signals)
    transfer=rebound.pop('concept_transfer')
    if (any(v['status']!='REBOUND_CONJECTURAL_DEFINITION' for v in transfer['dispositions'])
            or rebound!=empirical):
        raise Held('changed compiled conceptual definition or use')
    return rebound


def active_packet(history,rivals,domains,signals):
    """Conserve the latest matching named concept packet, if one exists."""
    ids=[r['id'] for r in rivals]
    for record in reversed(history):
        p=record.get('proposal') or {}
        if [r['id'] for r in p.get('rivals',())]!=ids:continue
        if not any(k in p for k in CONCEPT):continue
        if p['rivals']!=rivals or not all(k in p for k in BASE+CONCEPT):
            raise Held('changed historical conceptual packet')
        return recompile({k:p[k] for k in BASE+CONCEPT},domains,signals)
    return dict(reason='Reopened operational rivals from continuing scientific inquiry',rivals=rivals)
