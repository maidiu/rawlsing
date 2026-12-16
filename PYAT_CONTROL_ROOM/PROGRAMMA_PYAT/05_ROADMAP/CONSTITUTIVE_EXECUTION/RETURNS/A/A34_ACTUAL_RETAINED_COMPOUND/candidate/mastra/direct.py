"""Test-only direct I4 consumption of an observed conditional report test."""
from dataclasses import asdict, dataclass
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, semantic_hash
from rawlsing_next.pre553_learned_world_composition import (
    DirectProducerIngress, compose_direct_producer)
from mastra.families import Held
from mastra.referrals import confront


def _ref(kind,body):
    digest = semantic_hash(body)
    return ExactRef(kind,f"urn:mastra:generated:{kind}:sha256:{digest}",digest)


OWNER = _ref("ProducerOwner","MASTRA_GENERATED_REPORTING")
CONTRACT = _ref("ProducerContract","OBSERVED_LOCAL_REPORT_TEST_V1")
CEILING = "TEST_ONLY_PROVISIONAL_REPORT_IMPLICATION"


@dataclass(frozen=True)
class LocalClaim:
    # Keep canonical preimages available for historical explanation, even
    # when an earlier claim can no longer be received as current.
    material: str
    ingress: DirectProducerIngress


def recover(study,field,account,position):
    """Regenerate one supported extent without issuing or joining surveys."""
    if not account.search or not position:
        raise Held("a conditional search and nonempty generator are required")
    revision, = confront(study,[(field,account)],offers=())
    root, = revision.tests
    branch = next((b for b in root.branches if b.account.position==position),None)
    if branch is None or branch.observation is None or branch.unavailable:
        raise Held("direct route requires a complete observed local test")
    observation,counts,exceptions = branch.observation
    source = study.panels[account.search.panel].receipt.ref
    interpretation = asdict(account)
    interpretation.pop("scope")
    # Set-valued premises have no ranking. The generator and axis order
    # are part of the exact question. Solver choices are not.
    interpretation["markers"] = sorted(interpretation["markers"],key=canonical_json)
    interpretation["demand"] = sorted(set(account.demand))
    history = _ref("ModeledField",field.scope)
    mapping = _ref("ReportMapping",interpretation)
    replay = dict(contract=CONTRACT,source=source,observation=observation,
                  position=position,focus=branch.focus,history=history,mapping=mapping)
    explanation = dict(necessary=frozenset(branch.clauses),
                       known=frozenset(branch.known_clauses),counts=counts,
                       exceptions=sorted(exceptions),conclusion=branch.conclusion)
    body = dict(replay=replay,explanation=explanation,scope=field.scope,
                interpretation=interpretation,ceiling=CEILING)
    ingress = DirectProducerIngress(
        subject_ref=_ref("LocalReportTest",body),producer_owner_ref=OWNER,
        producer_contract_ref=CONTRACT,typed_state=branch.conclusion,
        determinant_refs=(source,observation,mapping,history),
        replay_ref=_ref("ReportReplay",replay),
        explanation_ref=_ref("ReportExplanation",explanation),semantic_ceiling=CEILING)
    return LocalClaim(canonical_json(body),ingress)


def receive(study,field,account,position,*,expected,contract):
    """The supplied I4 contract owns route authority and acceptance.
    An old body alone never authorizes reuse. No lifecycle actions.
    """
    actual = recover(study,field,account,position)
    # A successor can carry just the externally pinned exact reference.
    # It is compared to a fresh computation, never used as evidence.
    current = actual.ingress.subject_ref if type(expected) is ExactRef else actual
    if type(expected) not in (ExactRef,LocalClaim) or current!=expected:
        raise Held("direct claim changed since capture")
    return compose_direct_producer(contract,actual.ingress)
