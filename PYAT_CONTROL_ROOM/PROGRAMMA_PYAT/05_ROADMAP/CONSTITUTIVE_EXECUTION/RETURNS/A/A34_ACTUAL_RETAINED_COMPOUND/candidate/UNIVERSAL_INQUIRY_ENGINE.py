"""Observation-level regularity discovery, rival hypotheses and inquiry origination.

Works over any source-agnostic EvidenceFabric vocabulary: entity kinds,
predicates, predicates' observed values, contexts and times are data, not a
fixed ontology or instrument schema. Generated courts only; no original right.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from json import loads
from itertools import combinations
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, EvidenceFabric, canonical, digest,
)


@dataclass(frozen=True)
class Law:
    target: str
    conditions: tuple
    scope: tuple
    coverage: int
    support: int
    exceptions: int
    values: tuple
    status: str
    id: str = field(init=False)

    def __post_init__(self):
        if not self.target or not self.conditions:
            raise ValueError('law requires target and conditions')
        if self.coverage < 1 or self.support < 1 or self.support + self.exceptions != self.coverage:
            raise ValueError('invalid law support')
        object.__setattr__(self, 'id', digest({
            'target': self.target, 'conditions': self.conditions,
            'scope': self.scope, 'coverage': self.coverage,
            'support': self.support, 'exceptions': self.exceptions,
            'values': self.values, 'status': self.status}))

    def predicts(self, subject_values):
        return all(subject_values.get(p) == v for p, v in self.conditions)


@dataclass(frozen=True)
class RivalSet:
    target: str
    scope: tuple
    laws: tuple


@dataclass(frozen=True)
class Question:
    subject: Entity
    predicate: str
    kind: str
    reason: str
    context: tuple
    at: str | None
    evidence: tuple = ()
    priority: int = 0
    id: str = field(init=False)

    def __post_init__(self):
        if not self.predicate or not self.kind or not self.reason:
            raise ValueError('question requires subject predicate kind and reason')
        object.__setattr__(self, 'id', digest({
            'subject': self.subject.data(), 'predicate': self.predicate,
            'kind': self.kind, 'reason': self.reason,
            'context': self.context, 'at': self.at,
            'evidence': self.evidence, 'priority': self.priority}))


@dataclass(frozen=True)
class InquiryRecord:
    entity_kind: str
    at: str | None
    context_filter: tuple
    scope: tuple
    snapshot_digest: str
    laws: tuple
    rivals: tuple
    questions: tuple


@dataclass(frozen=True)
class InquiryRevision:
    before: str
    after: str
    survived: tuple
    contradicted: tuple
    added: tuple
    retained_questions: tuple


def _scope_tuple(at, context):
    ctx = tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items()))
    return (('context', ctx), ('at', at))


def _table(fabric, entity_kind, at=None, context=None):
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    if type(entity_kind) is not str or not entity_kind:
        raise ValueError('entity kind required')
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    rows = defaultdict(dict)
    conflicts = set()
    entities = set()
    for o in fabric.query(status='ASSERTED'):
        if o.subject.kind != entity_kind:
            continue
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        entities.add(o.subject)
        prior = rows[o.subject].get(o.predicate)
        if prior is not None and prior != o.value_json:
            conflicts.add((o.subject, o.predicate))
        else:
            rows[o.subject][o.predicate] = o.value_json
    for subject, predicate in conflicts:
        rows[subject].pop(predicate, None)
    return rows, sorted(entities, key=lambda e: (e.kind, e.key)), conflicts


def discover_laws(fabric, entity_kind, *, at=None, context=None,
                  conditions_per_law=2, min_support=2, max_exceptions=None,
                  max_laws=128):
    if type(conditions_per_law) is not int or not 1 <= conditions_per_law <= 3:
        raise ValueError('conditions_per_law must be 1..3')
    if type(min_support) is not int or min_support < 1:
        raise ValueError('positive min_support required')
    if max_exceptions is not None and (type(max_exceptions) is not int or max_exceptions < 0):
        raise ValueError('nonnegative max_exceptions required')
    if type(max_laws) is not int or max_laws < 1:
        raise ValueError('positive max_laws required')
    rows, entities, _ = _table(fabric, entity_kind, at, context)
    predicates = sorted({p for row in rows.values() for p in row})
    scope = _scope_tuple(at, context)
    laws = []
    seen = set()
    for target in predicates:
        others = [p for p in predicates if p != target]
        for width in range(1, min(conditions_per_law, len(others)) + 1):
            for condition_preds in combinations(others, width):
                groups = defaultdict(list)
                for subject, row in rows.items():
                    if target not in row or any(p not in row for p in condition_preds):
                        continue
                    condition = tuple((p, row[p]) for p in condition_preds)
                    groups[condition].append((subject, row[target]))
                for condition, values in groups.items():
                    coverage = len(values)
                    counts = Counter(v for _, v in values)
                    mode, support = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
                    exceptions = coverage - support
                    if coverage < min_support or support < min_support:
                        continue
                    if max_exceptions is not None and exceptions > max_exceptions:
                        continue
                    value_rows = tuple(sorted(counts.items()))
                    status = 'EXACT_REGULARITY' if exceptions == 0 else 'REGULARITY_WITH_EXCEPTIONS'
                    law = Law(target, condition, scope, coverage, support, exceptions,
                              value_rows, status)
                    if law.id in seen:
                        continue
                    seen.add(law.id)
                    laws.append(law)
    laws.sort(key=lambda l: (l.exceptions, -l.support, -l.coverage,
                             len(l.conditions), l.target, l.conditions))
    return tuple(laws[:max_laws])


def rival_sets(laws, *, per_target=4):
    if type(per_target) is not int or per_target < 1:
        raise ValueError('positive per_target required')
    groups = defaultdict(list)
    for law in laws:
        groups[(law.target, law.scope)].append(law)
    out = []
    for (target, scope), rows in sorted(groups.items()):
        kept = []
        for law in sorted(rows, key=lambda l: (l.exceptions, -l.support, -l.coverage,
                                               len(l.conditions), l.conditions)):
            if any(set(c for c, _ in law.conditions) == set(c for c, _ in prior.conditions)
                   and law.conditions == prior.conditions for prior in kept):
                continue
            kept.append(law)
            if len(kept) >= per_target:
                break
        if len(kept) > 1:
            out.append(RivalSet(target, scope, tuple(kept)))
    return tuple(out)


def originate_questions(fabric, laws, *, entity_kind, at=None, context=None,
                        max_questions=64):
    if type(max_questions) is not int or max_questions < 1:
        raise ValueError('positive max_questions required')
    rows, entities, conflicts = _table(fabric, entity_kind, at, context)
    scope = _scope_tuple(at, context)
    context_tuple = tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items()))
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    questions = []
    seen = set()

    def add(subject, predicate, kind, reason, evidence, priority):
        key = (subject, predicate, kind, reason)
        if key in seen:
            return
        seen.add(key)
        questions.append(Question(subject, predicate, kind, reason, context_tuple,
                                  at_text, tuple(evidence), priority))

    for subject, predicate in sorted(conflicts, key=lambda x: (x[0].kind, x[0].key, x[1])):
        add(subject, predicate, 'RESOLVE_CONFLICT', 'cross_source_conflict', (), 1000)
    for law in sorted(laws, key=lambda l: (l.exceptions, -l.support, len(l.conditions), l.id)):
        for subject in entities:
            row = rows[subject]
            if law.target in row:
                continue
            if law.predicts(row):
                add(subject, law.target, 'TEST_LAW', 'condition_matches_target_unobserved',
                    (law.id,), 100 + law.support - 10 * law.exceptions)
    observed_predicates = sorted({p for row in rows.values() for p in row})
    if laws:
        targets = tuple(sorted({law.target for law in laws}))
        for subject in entities:
            for predicate in targets:
                if predicate not in rows[subject]:
                    add(subject, predicate, 'OBSERVE_TARGET', 'regularity_target_unobserved',
                        (), 10)
    for idx, subject in enumerate(entities):
        missing = tuple(p for p in observed_predicates if p not in rows[subject])
        for predicate in missing[:2]:
            add(subject, predicate, 'COMPLETE_RELATION', 'predicate_missing_for_entity',
                (), 1)
    questions.sort(key=lambda q: (-q.priority, q.kind, q.subject.kind, q.subject.key,
                                  q.predicate, q.id))
    return tuple(questions[:max_questions])


def inquiry_record(fabric, entity_kind, *, at=None, context=None,
                   conditions_per_law=2, min_support=2, max_laws=128,
                   max_questions=64):
    laws = discover_laws(fabric, entity_kind, at=at, context=context,
                         conditions_per_law=conditions_per_law, min_support=min_support,
                         max_laws=max_laws)
    rivals = rival_sets(laws)
    questions = originate_questions(fabric, laws, entity_kind=entity_kind,
                                    at=at, context=context, max_questions=max_questions)
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    context_tuple = tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items()))
    return InquiryRecord(entity_kind=entity_kind, at=at_text, context_filter=context_tuple,
                         scope=_scope_tuple(at, context), snapshot_digest=fabric.snapshot_digest,
                         laws=laws, rivals=rivals, questions=questions)


def compare_inquiries(before, after):
    if type(before) is not InquiryRecord or type(after) is not InquiryRecord:
        raise ValueError('two InquiryRecord values required')
    old = {law.id: law for law in before.laws}
    new = {law.id: law for law in after.laws}
    old_q = {q.id: q for q in before.questions}
    new_q = {q.id: q for q in after.questions}
    return InquiryRevision(before.snapshot_digest, after.snapshot_digest,
                           tuple(old[i] for i in sorted(old.keys() & new.keys())),
                           tuple(old[i] for i in sorted(old.keys() - new.keys())),
                           tuple(new[i] for i in sorted(new.keys() - old.keys())),
                           tuple(new_q[i] for i in sorted(old_q.keys() & new_q.keys())))


@dataclass(frozen=True)
class SubpopulationReachabilityProfile:
    subgroup_id: str
    sampling_frame_included: bool
    instrument_captures_construct: bool
    route_gate_open: bool
    observed_positive_count: int
    observed_eligible_count: int
    uncertainty_halfwidth_ppm: int

    def __post_init__(self) -> None:
        if type(self.subgroup_id) is not str or not self.subgroup_id.strip():
            raise ValueError('subgroup_id must be a non-empty string')
        for fname in ('sampling_frame_included', 'instrument_captures_construct', 'route_gate_open'):
            if type(getattr(self, fname)) is not bool:
                raise ValueError(f'{fname} must be strictly bool')
        for fname in ('observed_positive_count', 'observed_eligible_count', 'uncertainty_halfwidth_ppm'):
            val = getattr(self, fname)
            if type(val) is not int or val < 0:
                raise ValueError(f'{fname} must be a non-negative int')
        if self.observed_positive_count > self.observed_eligible_count:
            raise ValueError('observed_positive_count cannot exceed observed_eligible_count')

    def classify_epistemic_silence(self, *, treat_unavailable_as_absence: bool = False) -> str:
        if type(treat_unavailable_as_absence) is not bool or treat_unavailable_as_absence:
            raise ValueError('unavailable observation may never be treated as absence')
        if not self.sampling_frame_included or not self.instrument_captures_construct or not self.route_gate_open:
            return 'UNOBSERVABLE_SILENCE_NOT_ABSENCE'
        if self.observed_eligible_count <= 0:
            return 'UNOBSERVED_ZERO_ELIGIBLE_NOT_ABSENCE'
        if self.observed_positive_count == 0:
            return 'CONFIRMED_NULL_IN_REACHABLE_FRAME'
        return 'HIDDEN_MINORITY_OBSERVED_IN_REACHABLE_FRAME'


@dataclass(frozen=True)
class VersionedSemanticJudgment:
    concept_id: str
    version: int
    instrument_id: str
    confidence_tier: str
    concept_scope: tuple[str, ...]
    certified_by_external_authority: bool
    parent_version_digest: str | None
    judgment_digest: str


@dataclass(frozen=True)
class ContradictionAndObservabilityPlan:
    reachability_classifications: tuple[tuple[str, str], ...]
    contradiction_detected: bool
    followup_question: Question | None
    prior_measurement_flagged_for_review: bool
    invalidated_dependent_conclusion_ids: tuple[str, ...]
    next_semantic_judgment: VersionedSemanticJudgment


def evaluate_reachability_and_contradiction_followup(
    *,
    profiles: tuple[SubpopulationReachabilityProfile, ...],
    prior_judgment: VersionedSemanticJudgment,
    contradicting_entity: Entity | None,
    contradicting_predicate: str | None,
    dependent_conclusion_ids: tuple[str, ...],
    new_instrument_id: str,
    revised_scope_on_instrument_change: tuple[str, ...],
    revised_confidence_on_instrument_change: str,
    treat_unavailable_as_absence: bool = False,
    self_certify_generated_hypothesis: bool = False,
    external_validation_authority_id: str | None = None,
    proposer_generator_id: str = 'INQUIRY_PROPOSER',
) -> ContradictionAndObservabilityPlan:
    """Classify frame/instrument/route reachability & silence, originate contradiction followup, and version semantic judgments."""
    if type(treat_unavailable_as_absence) is not bool or treat_unavailable_as_absence:
        raise ValueError('unavailable observation may never be treated as absence')
    if type(self_certify_generated_hypothesis) is not bool or self_certify_generated_hypothesis:
        raise ValueError('generated hypothesis may never certify itself')
    if external_validation_authority_id is not None:
        if type(external_validation_authority_id) is not str or not external_validation_authority_id.strip():
            raise ValueError('external_validation_authority_id must be non-empty str when provided')
        if external_validation_authority_id.strip().casefold() == proposer_generator_id.strip().casefold():
            raise ValueError('proposer generator cannot act as external validation authority')
    if type(profiles) is not tuple or not profiles or any(type(p) is not SubpopulationReachabilityProfile for p in profiles):
        raise ValueError('non-empty tuple of SubpopulationReachabilityProfile required')
    if type(prior_judgment) is not VersionedSemanticJudgment:
        raise ValueError('VersionedSemanticJudgment required')
    if type(new_instrument_id) is not str or not new_instrument_id.strip():
        raise ValueError('new_instrument_id required')

    classifications = tuple(
        (p.subgroup_id, p.classify_epistemic_silence(treat_unavailable_as_absence=False))
        for p in profiles
    )

    if (contradicting_entity is None) != (contradicting_predicate is None):
        raise ValueError('both contradicting_entity and contradicting_predicate must be supplied together')
    has_contradiction = contradicting_entity is not None and contradicting_predicate is not None
    followup_q = None
    review_prior = False
    invalidated = ()
    if has_contradiction:
        if type(contradicting_entity) is not Entity or type(contradicting_predicate) is not str or not contradicting_predicate.strip():
            raise ValueError('valid Entity and predicate required for contradiction followup')
        followup_q = Question(
            subject=contradicting_entity,
            predicate=contradicting_predicate.strip(),
            kind='CONTRADICTION_FOLLOWUP',
            reason='new_contradiction_reviews_prior_measurement',
            context=(),
            at=None,
            evidence=(),
            priority=2000,
        )
        review_prior = True
        invalidated = tuple(sorted({str(cid).strip() for cid in dependent_conclusion_ids if str(cid).strip()}))

    inst_changed = new_instrument_id.strip() != prior_judgment.instrument_id
    if inst_changed:
        if isinstance(revised_scope_on_instrument_change, (str, bytes)) or not isinstance(revised_scope_on_instrument_change, (tuple, list)):
            raise ValueError('revised_scope_on_instrument_change must be a tuple or list of non-empty strings')
        if any(type(s) is not str or not s.strip() for s in revised_scope_on_instrument_change):
            raise ValueError('revised_scope_on_instrument_change items must be non-empty strings')
        next_scope = tuple(sorted({s.strip() for s in revised_scope_on_instrument_change}))
        prior_norm_scope = tuple(sorted({s.strip() for s in prior_judgment.concept_scope if type(s) is str and s.strip()}))
        if not next_scope or next_scope == prior_norm_scope:
            raise ValueError('changed instrument must revise resulting concept scope')
        if type(revised_confidence_on_instrument_change) is not str or not revised_confidence_on_instrument_change.strip() or revised_confidence_on_instrument_change.strip() == prior_judgment.confidence_tier:
            raise ValueError('changed instrument must revise confidence tier')
        next_conf = revised_confidence_on_instrument_change.strip()
    else:
        next_scope = prior_judgment.concept_scope
        next_conf = 'UNDER_CONTRADICTION_REVIEW' if has_contradiction else prior_judgment.confidence_tier

    next_ver = prior_judgment.version + 1
    ext_certified = bool(external_validation_authority_id and external_validation_authority_id.strip() and not has_contradiction)
    j_payload = {
        'concept_id': prior_judgment.concept_id,
        'version': next_ver,
        'instrument_id': new_instrument_id.strip(),
        'confidence_tier': next_conf,
        'concept_scope': next_scope,
        'certified': ext_certified,
        'parent': prior_judgment.judgment_digest,
    }
    next_j = VersionedSemanticJudgment(
        concept_id=prior_judgment.concept_id,
        version=next_ver,
        instrument_id=new_instrument_id.strip(),
        confidence_tier=next_conf,
        concept_scope=next_scope,
        certified_by_external_authority=ext_certified,
        parent_version_digest=prior_judgment.judgment_digest,
        judgment_digest=digest(canonical(j_payload)),
    )
    return ContradictionAndObservabilityPlan(
        reachability_classifications=classifications,
        contradiction_detected=has_contradiction,
        followup_question=followup_q,
        prior_measurement_flagged_for_review=review_prior,
        invalidated_dependent_conclusion_ids=invalidated,
        next_semantic_judgment=next_j,
    )
