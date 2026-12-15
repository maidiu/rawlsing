"""Cold-pinned C6 profiles through the incumbent nonanticipating Horizon.
No selected profile, population probability, actor or world issuance.
Prepare derives candidate operands; read requires external admission and
replays the actual source before evaluating every admitted profile.
"""
from dataclasses import dataclass, replace
from C31_HORIZON_PARTICIPATION import describe, secure
from C33_BLOCK_LAW import Information, validate_information
from c6_provision_replay import PinnedEntrance, replay_provisions
from compound_profile_recipient import ProfileBinding, _profile_model
from mastra.families import Held
from mastra import recipient as r


@dataclass(frozen=True)
class PolicyProfilePremise:
    base: object
    bindings: tuple
    entries: tuple[PinnedEntrance, ...]
    warrant: str


@dataclass(frozen=True)
class Candidate:
    packet_ref: object
    models: tuple
    policy: object


@dataclass(frozen=True)
class PreparedPolicies:
    premise: PolicyProfilePremise
    demands: tuple
    candidates: tuple[Candidate, ...]


@dataclass(frozen=True)
class ProfileSecurity:
    packet_ref: object
    material_guaranteed_roles: int
    support: str
    common_policy_support: str | None = None


@dataclass(frozen=True)
class Reading:
    recipient: tuple[ProfileSecurity, ...]
    research: tuple  # C31 policy witnesses remain outside recipient view
    grade: str = 'HYPOTHETICAL_FIXED_PROFILE_NONANTICIPATING_SUPPORT__NO_SELECTION'


def prepare(study, finding, joined, premise, demands, *, admitted, packet_budget=128):
    """Pure derivation of prospective operands; no C6 replay or policy claim.

    A single mandatory recipient course must be identical across all arms.
    The policy may choose different paths to that course. Different courses
    require an independently specified correspondence, not this adapter.
    """
    from rawlsing_next.pre553_c6_seam_contextual_entrances import C6ContextualEntrance
    from rawlsing_next.pre553_empirical_objects import ExactRef
    joined, admitted = tuple(joined), frozenset(admitted)
    if (type(premise) is not PolicyProfilePremise or premise not in admitted
            or premise.base not in admitted or not premise.warrant or len(joined)<2
            or premise.base.arms != tuple(map(describe,joined))
            or len(premise.bindings)!=len(joined) or not premise.entries
            or type(packet_budget) is not int or packet_budget<1
            or len(premise.entries)>packet_budget):
        raise Held('unadmitted or overbudget profile-policy premise')
    _,q=r._resolve(study,finding)
    first=premise.bindings[0]
    if type(first) is not ProfileBinding or type(first.request) is not r.Situated:
        raise Held('exact profile binding required')
    common=first.request
    for j,b in zip(joined,premise.bindings):
        f,m,cut=j.field,j.correspondence,j.history.record.through
        if (type(b) is not ProfileBinding or type(b.request) is not r.Situated
                or b not in admitted or not b.source or not b.request.crosswalk
                or m not in admitted or j.history.record not in admitted
                or b.request.history_scope!=f.scope or b.request.source_query!=q.ref
                or b.request.role!=common.role or b.request.position!=common.position
                or b.request.activities!=common.activities or b.activity!=first.activity
                or not common.activities or len(set(common.activities))!=len(common.activities)
                or b.activity not in common.activities
                or any(k not in f.rules or f.rules[k].at<=cut for k in common.activities)
                or not any(l.activity==b.activity and l.bearer==common.role for l in m.links)):
            raise Held('unadmitted or unmatched prospective same-bearer course')
    if not demands or any(not paths or any(not path for path in paths) for paths in demands.values()):
        raise Held('nonempty policy demands required')
    # Conjunction: every satisfied role's path includes the mandatory course.
    joint=tuple((k,tuple(tuple(dict.fromkeys((*path,*common.activities))) for path in paths))
                for k,paths in demands.items())
    candidates=[];seen=set()
    for e in premise.entries:
        if (type(e) is not PinnedEntrance or type(e.receipt) is not C6ContextualEntrance
                or type(e.expected_ref) is not ExactRef or e.receipt.ref!=e.expected_ref
                or e.expected_ref in seen):
            raise Held('exact distinct receiver pins required')
        seen.add(e.expected_ref)
        packet=e.receipt
        cells=packet.material()['hypothetical_joint_configuration']
        if (len(cells)!=len(finding.question.axes) or
                r.canonical_json([c['candidate_state'] for c in cells[:len(study.positions)]])!=
                r.canonical_json(common.position)):
            raise Held('C6 profile and admitted position differ')
        models=tuple(_profile_model(study,j.correspondence,j.field,b,finding,packet)
                     for j,b in zip(joined,premise.bindings))
        policy=replace(premise.base,arms=tuple(describe(j,m) for j,m in zip(joined,models)))
        candidates.append(Candidate(e.expected_ref,models,policy))
    return PreparedPolicies(premise,joint,tuple(candidates))


def read(study,finding,joined,prepared,demands,*,minimum,admitted,offers=(),withdrawn=(),
         packet_budget=128,history_budget=128,budget=128,cell_budget=65536,
         robust_budget=0,information_by_packet=()):
    joined,admitted=tuple(joined),frozenset(admitted)
    if type(prepared) is not PreparedPolicies or prepared not in admitted:
        raise Held('independent derived policy admission required')
    current=prepare(study,finding,joined,prepared.premise,demands,admitted=admitted,
                    packet_budget=packet_budget)
    if current!=prepared or any(c.policy not in admitted or any(m not in admitted for m in c.models)
                                for c in current.candidates):
        raise Held('changed or unadmitted derived policy')
    if type(robust_budget) is not int or robust_budget<0:
        raise Held('invalid robust policy budget')
    offers=tuple(dict.fromkeys(tuple(q) for q in offers))
    withdrawn=tuple(withdrawn)
    information_by_packet=tuple(information_by_packet)
    info={}
    candidates={c.packet_ref:c for c in current.candidates}
    for ref,spec in information_by_packet:
        if (ref in info or ref not in candidates or type(spec) is not Information
                or spec not in admitted or not robust_budget):
            raise Held('unadmitted or unmatched packet information capability')
        policy=candidates[ref].policy
        validate_information(spec,policy,joined[0].history.record.through,
                             dict(policy.offices).values(),
                             tuple(('common',q) for q in offers),admitted,robust_budget)
        info[ref]=spec
    before=study.evidence(),study.calls
    packets=replay_provisions(study,finding,current.premise.entries,packet_budget=packet_budget)
    if tuple(p.ref for p,_ in packets)!=tuple(c.packet_ref for c in current.candidates):
        raise Held('lost cold-pinned profile')
    results=[]; grades=[]
    for c in current.candidates:
        result=secure(study,joined,c.policy,dict(current.demands),minimum=minimum,
                      admitted=admitted,prospective=c.models,offers=offers,withdrawn=withdrawn,
                      history_budget=history_budget,budget=budget,cell_budget=cell_budget,
                      robust_budget=robust_budget,information=info.get(c.packet_ref))
        if robust_budget and result.robust is None:
            raise Held('missing common-policy result')
        results.append((c.packet_ref,result))
        grades.append(ProfileSecurity(c.packet_ref,result.material.guaranteed_same,result.conclusion,
                                      None if result.robust is None else result.robust.conclusion))
    r._resolve(study,finding)
    if before!=(study.evidence(),study.calls):
        raise Held('retained evidence changed during plural policy read')
    return Reading(tuple(grades),tuple(results))
