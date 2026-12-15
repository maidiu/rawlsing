"""Detached CEI consumer of MASTRA practice transfer; no new issuer or solver."""
from dataclasses import dataclass


@dataclass(frozen=True)
class TransferReading:
    rounds: tuple
    rivals: tuple
    request: tuple | None
    next_operation: str
    authority: str = 'GENERATED_CANDIDATE_ONLY__NO_SCIENCE_WORLD_OR_ACTOR_ISSUANCE'


def project_transfer(rounds):
    """Retain the original witness objects; separate compatibility and necessity."""
    rounds = tuple(rounds)
    if not rounds:
        raise ValueError('NO_TRANSFER_RESULT')
    last = rounds[-1]
    discovery = last.discovery
    if len(discovery.rivals) != len(last.tests):
        raise ValueError('RIVAL_TEST_MISMATCH')
    rows = []
    seen = set()
    for rival, (strict, broad) in zip(discovery.rivals, last.tests):
        key = tuple(rival.predictors)
        if key in seen:
            raise ValueError('DUPLICATE_RIVAL')
        seen.add(key)
        states = strict.conclusion, broad.conclusion
        valid = {'IMPOSSIBLE', 'DEPENDS_ON_COHORT', 'ALL_COHORTS'}
        if any(s not in valid for s in states):
            raise ValueError('UNRECOGNIZED_REACH')
        # The permissive source extension contains strict support.
        order = {'IMPOSSIBLE': 0, 'DEPENDS_ON_COHORT': 1, 'ALL_COHORTS': 2}
        if order[states[0]] > order[states[1]]:
            raise ValueError('NONMONOTONE_EXTENSION')
        if states[1] == 'IMPOSSIBLE':
            status = 'CONTRADICTED_AT_MODELED_SCOPE'
        elif states[0] == 'IMPOSSIBLE':
            status = 'UNSEEN_PROFILE_REQUIRED_IF_ANALOGY_HELD'
        elif states[0] == 'ALL_COHORTS':
            status = 'STRICT_COMPATIBILITY_ALL_MODELED_COHORTS'
        else:
            status = 'STRICT_COMPATIBILITY_DEPENDS_ON_COHORT'
        rows.append(dict(predictors=key, counts=rival.counts,
                         local_challenge=rival.conclusion,
                         strict=states[0], permissive=states[1], status=status,
                         strict_witness=strict, permissive_witness=broad,
                         original_rival=rival))
    if not rows:
        next_op = 'RECONSIDER_VOCABULARY_OR_EXCLUSION_THRESHOLD'
    elif (all(r['status'] == 'CONTRADICTED_AT_MODELED_SCOPE' for r in rows)
          and getattr(discovery, 'refinement_status', 'NOT_REQUESTED') == 'PARTIAL'):
        next_op = 'CONTINUE_BOUNDED_PROFILE_REFINEMENT'
    elif all(r['status'] == 'CONTRADICTED_AT_MODELED_SCOPE' for r in rows):
        next_op = 'REOPEN_PRACTICE_ANALOGY_REPORTING_SELECTION_AND_MATERIAL_PREMISES'
    elif last.request is not None:
        next_op = 'OFFER_EXACT_DISCRIMINATING_MEASUREMENT_TO_EXISTING_ISSUER'
    elif any('DEPENDS_ON_COHORT' in (r['strict'], r['permissive']) for r in rows):
        next_op = 'RETAIN_UNRESOLVED_LAWS__NO_AVAILABLE_MEASUREMENT_SELECTED'
    else:
        next_op = 'RETAIN_SURVIVING_RIVALS__NO_RULE_IDENTIFICATION'
    return TransferReading(rounds, tuple(rows), last.request, next_op)


def transfer_and_project(source, study, field, analogy, record, *, admitted,
                         min_excluded, offers, jobs=0, issuer=None, **limits):
    """Use the incumbent transfer operation; issuance is explicit and external."""
    from mastra.participation import investigate_transfer
    if type(jobs) is not int or jobs < 0 or (jobs and issuer is None):
        raise ValueError('EXPLICIT_ISSUER_AND_JOB_BOUND_REQUIRED')
    rounds = investigate_transfer(source, study, field, analogy, record,
                                  admitted=admitted, min_excluded=min_excluded,
                                  offers=offers, jobs=jobs, issuer=issuer, **limits)
    return project_transfer(rounds)
