"""C157: preserve B144 named concepts when C117 consumes scientific rivals.

B125/B144 remains the compiler; B145 finds definitions in retained lineage.
No new measured role, source claim or empirical->material causal inference.
"""
from C115_BECOMING_FORMATIONS import require

GRADE='PROPOSED_FINITE_ABSTRACTIONS_NOT_NEW_MEASURED_ROLES'

def recompile(empirical,domains,signals):
    """Reverse only the stored claim-use references; delegate actual grammar.

    The compiler sorts expanded claims. Restore referenced claims in the
    original concept-use order before the other claims so exact metadata
    parity also holds for multiple concept references in one rival.
    """
    from B125_SEMANTIC_ORIGINATION import compile_rivals,digest
    require(type(empirical) is dict and set(empirical) in (
            {'rivals','reason'},{'rivals','reason','concepts','concept_uses','concept_grade'}),
            'unexpected compiled scientific packet')
    raw={'reason':empirical['reason'],'rivals':[
        {k:v for k,v in r.items() if k not in ('id','operational_signature')}
        for r in empirical['rivals']]}
    if 'concepts' not in empirical:
        require(compile_rivals(raw,domains,signals)==empirical,'changed compiled scientific proposal')
        return empirical
    require(empirical['concept_grade']==GRADE and type(empirical['concept_uses']) is list,
            'invalid named conceptual claim metadata')
    refs={}
    for use in empirical['concept_uses']:
        require(type(use) is dict and set(use)=={'rival_id','claims'}
                and type(use['rival_id']) is str and use['rival_id'] not in refs
                and type(use['claims']) is list and use['claims'],
                'invalid conceptual rival use')
        refs[use['rival_id']]=use['claims']
    require(set(refs)<={r['id'] for r in empirical['rivals']},'unbound conceptual rival use')
    for rival,row in zip(empirical['rivals'],raw['rivals']):
        claims={digest(c):c for c in rival['claims']}
        require(len(claims)==len(rival['claims']),'duplicate expanded scientific claim')
        ordered=[];seen=set()
        for ref in refs.get(rival['id'],()):
            require(type(ref) is dict and set(ref)=={'claim','event','given'}
                    and type(ref['claim']) is str and ref['claim'] in claims and ref['claim'] not in seen
                    and (ref['event'] is not None or ref['given'] is not None),
                    'unbound conceptual claim use')
            key=ref['claim'];seen.add(key);claim=dict(claims[key])
            for k in ('event','given'):
                if ref[k] is not None:claim[k]=ref[k]
            ordered.append(claim)
        row['claims']=ordered+[c for k,c in claims.items() if k not in seen]
    raw['concepts']=empirical['concepts']
    require(compile_rivals(raw,domains,signals)==empirical,
            'changed conceptual definition, use or expanded scientific proposal')
    return empirical


def conceptual_context(study,cut,empirical,history,signals,*,cell_budget):
    """Current local B144 diagnostic, not historical or material proof.

    For a frozen family, B145 selects the source proposal whose exact
    active rival identities match. Prior diagnostic results are never
    reused as current local observations.
    """
    packet=empirical
    if history is not None:
        if not any((r.get('proposal') or {}).get('concepts') for r in history):
            return None  # legacy: no optional dependency or metadata
        from B145_CONCEPTUAL_TRANSPORT import source_packet
        packet=source_packet(history,empirical['rivals'],empirical['reason'])
        if 'concepts' not in packet:return None
        packet=dict(packet,concept_grade=GRADE)
    if 'concepts' not in packet:return None
    from B144_CONCEPTUAL_ABSTRACTION import diagnose
    recompile(packet,cut['domains'],signals)
    diagnostics=diagnose(study,cut,packet['concepts'],max_cells=min(cell_budget,4096))
    return dict(cut=cut['cut'],definitions=packet['concepts'],uses=packet['concept_uses'],
                diagnostics=diagnostics,grade=GRADE)
