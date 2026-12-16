"""Detached plural C6 provision over the same observed joint and material cases.
Requires A24 refine_many, not a new source/actor/world issuer.
D10 joined guard with B26 exact entrance/disclosure binding.
"""
from dataclasses import dataclass
from fractions import Fraction as F


@dataclass(frozen=True)
class Provision:
    request: object
    source: object
    base: object
    empirical_state: str
    material: object
    entrances: tuple  # (actual C6 receipt, actual held world prefix)
    withheld: bool


def _plans(raw, cases, refined, prefix, canonical_json, Held):
    """Internal full-cell proposals, checked against the live conditional law."""
    if len(cases)!=len(refined):
        raise Held('incomplete refinement batch')
    full={}
    for c in raw:
        values=tuple(c['output_states']); n=c['raw_count']; key=canonical_json(values)
        if key in full or type(n) is not int or n<0:
            raise Held('invalid full joint cell')
        full[key]=(values,n)
    plans=[]
    for (field,request),answer in zip(cases,refined):
        if (answer['request']!=request or answer['material'].scope!=field.scope
                or answer['selection'] is not None or answer['route_probability'] is not None):
            raise Held('changed or issuing material refinement')
        fixed=(*request.position,*prefix)
        selected={k:(v,n) for k,(v,n) in full.items()
                  if n and canonical_json(v[:len(fixed)])==canonical_json(fixed)}
        total=sum(n for _,n in selected.values())
        expected={canonical_json(v[len(fixed):]):F(n,total) for v,n in selected.values()}
        received={canonical_json(v):p for v,p in answer['source_full_case_law']}
        if (len(received)!=len(answer['source_full_case_law']) or received!=expected
                or answer['empirical_state']!=('CONDITIONAL_SOURCE_SUPPORT' if total else 'NO_OBSERVED_PREFIX')):
            raise Held('conditional law differs from same full joint')
        plans.append(selected)
    return tuple(plans)


def _validate_request(entrance,slot,seed,min_disclosure_cell_n,budget,packet_budget=None):
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT,ENTRY_NADIA
    if (entrance not in (ENTRY_PARENT,ENTRY_NADIA) or type(slot) is not str or not slot.strip()
            or len(slot)>96 or type(seed) is not int or seed<0 or type(min_disclosure_cell_n) is not int
            or not 2<=min_disclosure_cell_n<=1000 or type(budget) is not int or budget<1):
        raise ValueError('invalid bounded sourcefree provision request')
    if packet_budget is not None and (type(packet_budget) is not int or packet_budget<1):
        raise ValueError('positive packet budget required')


def _build_envelope(r,q,ret,Held):
    build=r.build_empirical_field_forge_v3_handoff(
        query=q,execution=ret.first_consumer.execution,conditioner_index=0,
        comparison_request=r.DHIKRComparisonRequest(target_axis=2,predictor_axes=(0,1,3),max_depth=2),
        sourcefree_origin_assertion=r.SOURCEFREE_ASSERTION)
    if build.first_consumer.knowledge.ref!=ret.first_consumer.knowledge.ref:
        raise Held('C6 source drift')
    return build.envelope,build.external_pin


class _FamilyEnvelope:
    """One-entry, invocation-local reuse of an already built sourcefree envelope.

    The existing owner still reads S04 live for every request. Reuse requires
    the same owner and retained first-consumer object, with exact source pins.
    Cache neither admission nor a material answer, path, packet or world.
    """
    def __init__(self):self.entry=None

    def get(self,r,owner,q,ret,Held):
        first=ret.first_consumer
        try:
            e=first.execution
            identity=(q.ref,e.query_ref,e.source_scope_mode,e.release_refs,
                      tuple(f.ref for f in e.facts),first.knowledge.ref,
                      first.receipt.ref,first.ff01.ref)
        except (AttributeError,TypeError):
            return _build_envelope(r,q,ret,Held)
        old=self.entry
        if old is not None and old[0] is owner and old[1] is first and old[2]==identity:
            return old[3]
        pair=_build_envelope(r,q,ret,Held)
        self.entry=(owner,first,identity,pair)
        return pair


def _from_refined(s,finding,cases,refined,*,entrance,slot,seed,prefix=(),
                  min_disclosure_cell_n=2,budget=128,packet_budget=None,_family_envelope=None):
    """Private C6 assembly from live, already validated refinement results.

    Caller must obtain these in the same operation, never from stored or
    caller-asserted output. No source or material refinement is repeated.
    """
    from mastra import recipient as r
    from mastra.families import Held
    from rawlsing_next.pre553_c6_seam_contextual_entrances import (
        HELD_WORLD_STATE,as_nonissuing_world_conditioned_prefix)
    _validate_request(entrance,slot,seed,min_disclosure_cell_n,budget,packet_budget)
    cases,refined=tuple(cases),tuple(refined)
    if len(cases)!=len(refined):raise Held('incomplete refinement batch')
    if not cases:return ()
    calls=s.calls
    owner,q=r._resolve(s,finding)
    if len(s.positions)!=2 or len(q.target_refs)!=4:
        raise Held('C6 requires two position and two repertoire axes')
    raw=finding.receipt.material()['complete_output_cells']
    if any(len(c['output_states'])!=len(q.target_refs) for c in raw):
        raise Held('changed full joint arity')
    plans=_plans(raw,cases,refined,prefix,r.canonical_json,Held)
    all_cells={k:vn for plan in plans for k,vn in plan.items()}
    if len(all_cells)>budget:raise Held('incomplete plural C6 budget')
    packets={}
    # B26: below-caller-threshold cells cannot be qualified by the higher
    # owner threshold. Do not build a C4/C5/C6 envelope just to withhold all.
    candidates={k:vn for k,vn in all_cells.items() if vn[1]>=min_disclosure_cell_n}
    if candidates:
        ret=owner.read_s04(q.ref,conditioner_index=0)
        envelope,pin=(_build_envelope(r,q,ret,Held) if _family_envelope is None else
                      _family_envelope.get(r,owner,q,ret,Held))
        required=max(min_disclosure_cell_n,envelope.material()['min_branch_n'])
        qualified={k:vn for k,vn in candidates.items() if vn[1]>=required}
        if packet_budget is not None and len(qualified)>packet_budget:
            raise Held('incomplete plural C6 packet budget')
        for key,(values,n) in qualified.items():
            path=r.run_v3_sourcefree_context_path(envelope=envelope,external_pin=pin,
                starting_conditions=dict(enumerate(values)),steps=(),seed=seed,min_context_n=required)
            receipt=r.assemble_c6_contextual_entrance(envelope=envelope,external_pin=pin,
                path=path,entrance=entrance,slot=slot,min_disclosure_cell_n=min_disclosure_cell_n)
            m=receipt.material()
            if (m.get('entrance')!=entrance or m.get('scenario_slot_not_actor_id')!=slot.strip()
                    or m.get('min_disclosure_cell_n')!=min_disclosure_cell_n
                    or m.get('conditioned_raw_n_if_disclosable')!=n
                    or r.canonical_json(tuple((x['axis'],x['exact_state'])
                            for x in m.get('source_states_conditioning',())))
                       !=r.canonical_json(tuple(enumerate(values)))):
                raise Held('C6 requested entrance or conditioning changed')
            if (m['whole_case_state']!='SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON'
                    or r.canonical_json([x['candidate_state'] for x in m['hypothetical_joint_configuration']])!=key
                    or m['original_selected_cell_n_if_disclosable']!=n
                    or m['original_data_usable'] is not False or m['world_or_actor_issuer'] is not None
                    or m['actor_state_transition'] is not None):
                raise Held('C6 whole-cell support or authority changed')
            world=as_nonissuing_world_conditioned_prefix(receipt=receipt,envelope=build.envelope,
                external_pin=build.external_pin,path=path,expected_receipt_ref=receipt.ref)
            if world.step['state']!=HELD_WORLD_STATE or world.step['cells']:
                raise Held('unlicensed positive world result')
            packets[key]=(receipt,world)
    r._resolve(s,finding)
    if s.calls!=calls:raise Held('unexpected source acquisition')
    return tuple(Provision(a['request'],a['source'],a['base'],a['empirical_state'],a['material'],
                          tuple(packets[k] for k in plan if k in packets),any(k not in packets for k in plan))
                 for a,plan in zip(refined,plans))


def provisions(s,finding,cases,*,slice_ref,entrance,slot,seed,prefix=(),withdrawn=(),
               min_disclosure_cell_n=2,budget=128,packet_budget=None):
    """Standalone plural sourcefree provision; never sample a life."""
    from mastra import recipient as r
    from mastra.families import Held
    _validate_request(entrance,slot,seed,min_disclosure_cell_n,budget,packet_budget)
    cases=tuple(cases)
    if not cases:return ()
    calls=s.calls
    refined=r.refine_many(s,finding,cases,slice_ref=slice_ref,prefix=prefix,withdrawn=withdrawn)
    result=_from_refined(s,finding,cases,refined,entrance=entrance,slot=slot,seed=seed,
                         prefix=prefix,min_disclosure_cell_n=min_disclosure_cell_n,budget=budget,
                         packet_budget=packet_budget)
    if s.calls!=calls:raise Held('unexpected source acquisition')
    return result
