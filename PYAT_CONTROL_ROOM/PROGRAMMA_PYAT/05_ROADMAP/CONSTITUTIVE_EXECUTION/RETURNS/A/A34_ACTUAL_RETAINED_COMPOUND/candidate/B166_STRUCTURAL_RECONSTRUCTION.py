"""Challenge a revised mechanism family with retained experimental experience.

The experiment semantics must be conserved; new rival-specific node mappings
require fresh admission. No transfer of actual causal identity is inferred.
"""
from dataclasses import asdict, dataclass, replace
import json
from B163_STRUCTURAL_EXPERIMENT import Plan
from B164_STRUCTURAL_RECEIVING import _contract
from B165_STRUCTURAL_EXPERIENCE import Experience


@dataclass(frozen=True)
class Reconstruction:
    predecessor_experience: str
    successor_abduction: str
    successor_plan: str
    warrant: str


@dataclass(frozen=True)
class Challenge:
    reconstruction: Reconstruction
    retained_cells: tuple
    candidates: tuple
    surviving: tuple[str, ...]
    status: str
    grade: str
    identity: str


def _semantics(p):
    return {e.key: (e.setting, e.probes) for e in p.design.experiments}


def _challenge(previous, old_plan, new_plan, reconstruction, admitted, hold):
    if (type(previous) is not Experience or type(old_plan) is not Plan or type(new_plan) is not Plan
            or type(reconstruction) is not Reconstruction or reconstruction not in admitted
            or previous.alignment.plan != old_plan.identity
            or reconstruction.predecessor_experience != previous.identity
            or reconstruction.successor_abduction != new_plan.design.abduction
            or reconstruction.successor_plan != new_plan.identity
            or type(reconstruction.warrant) is not str or not reconstruction.warrant.strip()
            or len(reconstruction.warrant) > 4096):
        raise hold('unadmitted or unrelated structural reconstruction')
    if old_plan.design.abduction == new_plan.design.abduction or old_plan.snapshot != new_plan.snapshot:
        raise hold('changed baseline or unchanged conjectural family')
    old_semantics = _semantics(old_plan)
    if old_semantics != _semantics(new_plan):
        raise hold('changed experiment settings or predicted probe census')
    new_indices = {e.key: i for i, e in enumerate(new_plan.design.experiments)}
    constraints = []
    for i, j, key, probe, grade, readings in previous.cells:
        if (not 0 <= i < len(old_plan.design.experiments)
                or old_plan.design.experiments[i].key != key
                or not 0 <= j < len(old_plan.design.experiments[i].probes)
                or old_plan.design.experiments[i].probes[j] != probe):
            raise hold('unbound retained experimental cell')
        constraints.append((new_indices[key], j, key, probe, 'retained experimental experience', grade))
    return _contract(new_plan.outcome_support, tuple(sorted(constraints)))


def challenge(history, old_plan, old_abduction, baseline_fabric, results, frames,
              new_abduction, new_plan, reconstruction, *, old_admitted, new_admitted, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from B163_STRUCTURAL_EXPERIMENT import replay
    from B165_STRUCTURAL_EXPERIENCE import verify_history
    from UNIVERSAL_EVIDENCE_INTERFACE import digest
    if any(type(x) is not tuple for x in (old_admitted, new_admitted, admitted)):
        raise ScienceHold('independent reconstruction admissions required')
    experience = verify_history(history, old_plan, old_abduction, baseline_fabric, results, frames,
                                baseline_admitted=old_admitted, admitted=admitted)
    replay(new_plan, new_abduction, baseline_fabric, admitted=new_admitted)
    if (old_abduction.inquiry != new_abduction.inquiry
            or old_abduction.snapshot != new_abduction.snapshot
            or old_abduction.observation_pin != new_abduction.observation_pin
            or old_abduction.packet == new_abduction.packet):
        raise ScienceHold('reconstruction must change conjecture, not baseline inquiry')
    candidates, surviving, status = _challenge(experience, old_plan, new_plan, reconstruction, admitted, ScienceHold)
    c = Challenge(reconstruction, experience.cells, candidates, surviving, status,
                  'REVISED_FAMILY_CHALLENGED_BY_RETAINED_CONDITIONAL_EXPERIENCE', '')
    return replace(c, identity=digest({k:v for k,v in asdict(c).items() if k!='identity'}))


def verify(record, *args, **kwargs):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    if type(record) is not Challenge or record != challenge(*args, **kwargs):
        raise ScienceHold('changed mechanism-family reconstruction challenge')
    return record


def propose(history, old_plan, old_abduction, baseline_fabric, results, frames, proposer,
            *, old_admitted, admitted, node_cap=1024, assignment_cap=32768):
    """Solicit a new conjectural family; independent design admission still follows."""
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from B162_STRUCTURAL_ABDUCTION import abduct, _probe
    from B165_STRUCTURAL_EXPERIENCE import verify_history
    from B156_OBSERVATION_CONTINUATION import _receipt
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    from B125_SEMANTIC_ORIGINATION import decode_proposal
    from UNIVERSAL_EVIDENCE_INTERFACE import canonical, digest
    e = verify_history(history, old_plan, old_abduction, baseline_fabric, results, frames,
                       baseline_admitted=old_admitted, admitted=admitted)
    obs = _probe(old_abduction.inquiry, baseline_fabric, old_admitted)
    prompt = canonical(dict(task='Construct genuinely distinct revised mechanisms that can be challenged by the retained experience. No observations, causal rights, or intervention rights may be invented.',
        baseline=obs, previous_packet=json.loads(old_abduction.packet), previous_experience=e.identity,
        previous_status=e.status, retained_cells=e.cells, experiments=[asdict(x) for x in old_plan.design.experiments],
        grammar=dict(expressions=[['const',True],['node','prior node'],['and','expr','expr'],['or','expr','expr'],['not','expr']]),
        output=dict(reason='reason for revision',rivals=[dict(name='rival',account='mechanism',inputs=['hypothetical input'],
            equations=[dict(name='intermediate',meaning='provisional mechanism',expr=['node','hypothetical input'])],
            outputs={p.name:'intermediate' for p in old_abduction.inquiry.probes})])))
    if len(prompt.encode()) > 2_000_000:
        raise ScienceHold('structural revision solicitation prompt cap')
    raw = proposer(prompt)
    receipt = canonical(receipt_for(proposer,prompt,raw)); _receipt(prompt,raw,receipt)
    revised = abduct(old_abduction.inquiry, baseline_fabric, decode_proposal(raw), admitted=old_admitted,
                     node_cap=node_cap, assignment_cap=assignment_cap)
    if revised.observation_pin != digest(obs) or revised.packet == old_abduction.packet:
        raise ScienceHold('unchanged mechanism packet or changed evidence during revision')
    return revised, prompt, raw, receipt
