"""C160: formation-facing projection of B147's exact named science.

B147/B135 own canonical reconstruction and frozen diagnostic replay. C uses
that exact same-operation result or invokes B144 on a fresh/additive cut.
No second concept compiler, new measured role, or material causal warrant.
"""
from C115_BECOMING_FORMATIONS import require
from B147_FROZEN_CONCEPTS import recompile  # shared owner, no local reconstruction

GRADE='PROPOSED_FINITE_ABSTRACTIONS_NOT_NEW_MEASURED_ROLES'

def conceptual_context(study,cut,empirical,*,origin=None):
    """Project the already validated scientific packet into formation context.

    origin, if supplied, is the actual same-operation B135 reopening, not a
    historical diagnostic or caller-granted observation. Fresh and additive
    reads use the same independent B144 diagnostic cap as B135 (4096).
    """
    from B125_SEMANTIC_ORIGINATION import digest
    require(type(empirical) is dict and (origin is None or
            (type(origin) is dict and origin.get('kind')=='FROZEN_CONTINUING_RESEARCH'
             and origin.get('cut')==cut['cut'])),
            'unbound scientific formation context')
    if 'concepts' not in empirical:
        require(origin is None or 'conceptual_diagnostics' not in origin,
                'conceptual diagnostic without named definition')
        return None
    require(empirical.get('concept_grade')==GRADE and empirical['concepts']
            and empirical.get('concept_uses'),'changed conceptual packet')
    if origin is None:
        from B144_CONCEPTUAL_ABSTRACTION import diagnose
        diagnostics=diagnose(study,cut,empirical['concepts'],max_cells=4096)
    else:
        diagnostics=origin.get('conceptual_diagnostics')
    require(type(diagnostics) is list and len(diagnostics)==len(empirical['concepts'])
            and all(type(v) is dict and v.get('definition_digest')==digest(c)
                    for c,v in zip(empirical['concepts'],diagnostics)),
            'changed current conceptual diagnostic identity')
    return dict(cut=cut['cut'],reason=empirical['reason'],definitions=empirical['concepts'],
                uses=empirical['concept_uses'],diagnostics=diagnostics,grade=GRADE)
