"""Transport scientific conjectures into a distinct, incompletely measured Study.

Use existing correspondence, compiler, compatible-law adjudication and inquiry
history. A foreign observed joint is never a retained joint on the target.
"""
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import read_cut, originate, digest, freeze
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence, align
from B126_SEMANTIC_CONTINUATION import _validate_history, _reopen, adjudicate, _bank_record
from B129_SEMANTIC_TRANSPORT import _roles_used, _assess
from B140_CONTEXTUAL_CONTINUATION import translate
from B132_RESEARCH_PORTFOLIO import planning, selection
from B138_SEMANTIC_SOLICITATION import choose


def _cut_pin(cut):
    # Deliberately distinct from the B85 single observed-panel pin.
    return ('TARGET_RETAINED_CUT@1', cut['cut'], digest(cut['basis']),
            tuple(digest(p) for p in cut['pins']))


def target_pin(study):
    """Exact target census for explicit correspondence; not an observed joint."""
    return _cut_pin(read_cut(study))


def begin(study, panel, history, target, correspondence, *, roles,
          authorized_offers=(), cell_budget=8192, timeout_ms=2000, pair_budget=8):
    """Create a target-local inquiry root without first measuring its missing joint.

    The supplied offers are discriminant options, not an issuance decision.
    This operation never invokes an issuer or a model. The normal B126 pursue
    operation may subsequently receive an explicitly authorized local query.
    """
    from mastra.inquiry import Study
    if (type(study) is not Study or type(target) is not Study or study is target
            or study.basis_ref == target.basis_ref):
        raise Held('distinct incumbent source and target Study bases required')
    if (type(correspondence) is not Correspondence or type(correspondence.warrant) is not str
            or not correspondence.warrant.strip() or not history):
        raise Held('explicit correspondence and active source history required')
    _validate_history(history)
    source = read_cut(study); local = read_cut(target)
    if source['basis'] == local['basis']:
        raise Held('distinct measured bases required, not merely distinct Study handles')
    calls = (study.calls, target.calls)
    rivals, _ = _reopen(study, history[-1], source)
    roles, panel = tuple(roles), tuple(panel)
    if (not rivals or not roles or len(roles) > 16 or len(set(roles)) != len(roles)
            or not set(roles) <= set(panel) or not _roles_used(rivals) <= set(roles)):
        raise Held('bounded explicit source roles must cover active rivals')
    study._roles(roles)
    source_domains = {a: source['domains'][a] for a in roles}
    read = study._scientific_panel(panel)
    if correspondence.source_pin != read[0] or correspondence.target_pin != _cut_pin(local):
        raise Held('changed source panel or target retained census correspondence')
    aligned, n = align(read[1], panel, roles, source_domains)
    source_assessment = _assess(dict(aligned), rivals, roles, n)
    mapped = [b for _, b, _ in correspondence.roles]
    target._roles(tuple(mapped))
    ground = dict(kind='TRANSPORTED_CONJECTURE_UNOBSERVED_TARGET_JOINT', scope=mapped,
        source_history=history[-1]['id'], source_cut=source['cut'],
        source_panel=digest(read[0]), target_cut=local['cut'],
        target_census=digest(_cut_pin(local)), correspondence_digest=digest(correspondence),
        grade='FOREIGN_CONJECTURE_PROVENANCE_NOT_TARGET_OBSERVATION')
    ground['id'] = digest((local['cut'], ground))
    from B145_CONCEPTUAL_TRANSPORT import source_packet
    packet=source_packet(history,rivals,'Transport active rivals for local discrimination')
    compiled, expected = translate(packet,roles,source_domains,local['domains'],correspondence,ground,None,
        source_concept_domains=source['domains'])
    if compiled.get('concepts'):
        from B144_CONCEPTUAL_ABSTRACTION import diagnose
        compiled['conceptual_diagnostics']=diagnose(target,local,compiled['concepts'],max_cells=min(cell_budget,4096))
    if expected is not None:
        raise Held('unmeasured target cannot inherit validation counts')
    active = compiled['rivals']; focus = _roles_used(active)
    if any(focus <= set(p[0]) for p in local['pins']):
        raise Held('target full focus already retained; use observed comparison')
    offers = tuple(map(tuple, authorized_offers))
    assessment = adjudicate(target, active, authorized_offers=offers,
        cell_budget=cell_budget, timeout_ms=timeout_ms, pair_budget=pair_budget)
    if (assessment['grade'] != 'COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
            or assessment['cut'] != local['cut']
            or [r['id'] for r in assessment['rivals']] != [r['id'] for r in active]
            or assessment.get('observed_n') is not None
            or assessment.get('observed_pin') is not None):
        raise Held('partial target adjudication must not report observed joint')
    options = digest((cell_budget, timeout_ms, pair_budget))
    origins = originate(target, budget=0, bridge_budget=0, higher_budget=0)
    _, solicitation = choose(target, local, (), [], [], limit=1, max_cells=min(cell_budget, 4096))
    current = dict(panels=[dict(id=digest(p), axes=list(p[0])) for p in local['pins']],
                   offers=offers, evaluation_options=options)
    research = planning((), current)
    transfer = dict(source_history=history[-1]['id'], source_cut=source['cut'],
        target_cut=local['cut'], correspondence=freeze(correspondence),
        source_rivals_digest=digest(rivals), source_assessment=source_assessment,
        source_model_receipt=history[-1].get('model_receipt'),
        rivals=[dict(source=r['id'], local=l['id'], foreign_grounds=r['grounds'])
                for r, l in zip(rivals, active)],
        grade='LOCAL_COMPATIBLE_LAW_TEST_OF_TRANSPORTED_CONJECTURES_NOT_OBSERVED_TRANSFER')
    if (read_cut(study) != source or read_cut(target) != local
            or study._scientific_panel(panel) != read or (study.calls, target.calls) != calls):
        raise Held('changed source or target grounds during partial contextual continuation')
    return _bank_record(local, parent=None, authorized_offers=offers,
        evaluation_options=options, research=research, reopened=[], held_reopenings=[],
        chosen=selection(assessment, []), origins=origins, solicitation_record=solicitation,
        compiled=compiled, model_receipt=None, active=active, active_signals=[ground],
        reassessment=None, assessment=assessment, operational_revision=True,
        contextual_transfer=transfer)
