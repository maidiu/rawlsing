"""Cold reentry of A29/B26 full-cell C6 proposals on a live retained finding.

No new archive or issuer. The receiver supplies independently held C6 refs
and the original seed. Material histories and staffing are NOT replayed here.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PinnedEntrance:
    receipt: object
    expected_ref: object
    seed: int


def replay_provisions(s, finding, entries, *, packet_budget=128):
    """Rebuild C4 once and each C5 path before incumbent C6 replay.

    Reuse incumbent source closure and C6 replay/held-world consumer. A
    receipt's own hash is not independent authorization. Only the receiving
    caller can supply the separately retained expected ref. Successful replay
    proves neither a historical route nor permission to instantiate an actor.
    """
    from mastra import recipient as r
    from mastra.families import Held
    from rawlsing_next.pre553_empirical_objects import ExactRef, exact_ref
    from rawlsing_next.pre553_c6_seam_contextual_entrances import (
        C6ContextualEntrance, ENTRY_PARENT, ENTRY_NADIA, HELD_WORLD_STATE,
        as_nonissuing_world_conditioned_prefix,
    )
    if type(packet_budget) is not int or packet_budget < 1:
        raise ValueError('positive bounded C6 replay budget required')
    entries = tuple(entries)
    if len(entries) > packet_budget:
        raise Held('incomplete plural C6 replay budget')
    if not entries:
        return ()
    validated = []
    seen = set()
    for entry in entries:
        if (type(entry) is not PinnedEntrance
                or type(entry.receipt) is not C6ContextualEntrance
                or type(entry.expected_ref) is not ExactRef
                or entry.receipt.ref != entry.expected_ref
                or type(entry.seed) is not int or entry.seed < 0):
            raise Held('independent C6 receipt and seed binding required')
        if entry.expected_ref in seen:
            raise Held('deduplicate identical C6 refs before replay')
        seen.add(entry.expected_ref)
        m = entry.receipt.material()
        n = m['original_selected_cell_n_if_disclosable']
        threshold = m['min_disclosure_cell_n']
        context = m['source_states_conditioning']
        if (m['entrance'] not in (ENTRY_PARENT, ENTRY_NADIA)
                or m['whole_case_state'] != 'SOURCEFREE_CELL_PROPOSAL_ONLY__NO_PERSON'
                or type(threshold) is not int or not 2 <= threshold <= 1000
                or type(n) is not int or n < threshold
                or len(context) != 4 or tuple(c['axis'] for c in context) != (0,1,2,3)
                or m['original_data_usable'] is not False
                or m['world_or_actor_issuer'] is not None
                or m['actor_state_transition'] is not None):
            raise Held('not an A29 full-cell nonissuing proposal')
        validated.append((entry,m,n,threshold,context))
    calls = s.calls
    owner,q = r._resolve(s,finding)
    targets = tuple(map(exact_ref,q.target_refs))
    if len(s.positions)!=2 or len(targets)!=4:
        raise Held('C6 requires two position and two repertoire axes')
    full = {}
    for cell in finding.receipt.material()['complete_output_cells']:
        key = r.canonical_json(cell['output_states'])
        n = cell['raw_count']
        if key in full or len(cell['output_states'])!=4 or type(n) is not int or n<0:
            raise Held('invalid live full joint')
        full[key] = n
    for _,m,n,_,context in validated:
        if (tuple(exact_ref(c['target_ref']) for c in context)!=targets
                or full.get(r.canonical_json([c['exact_state'] for c in context]))!=n):
            raise Held('C6 receipt changed retained full-cell support or axes')
    ret=owner.read_s04(q.ref,conditioner_index=0)
    build=r.build_empirical_field_forge_v3_handoff(
        query=q,execution=ret.first_consumer.execution,conditioner_index=0,
        comparison_request=r.DHIKRComparisonRequest(target_axis=2,predictor_axes=(0,1,3),max_depth=2),
        sourcefree_origin_assertion=r.SOURCEFREE_ASSERTION)
    if build.first_consumer.knowledge.ref!=ret.first_consumer.knowledge.ref:
        raise Held('C6 replay source drift')
    result=[]
    for entry,m,n,threshold,context in validated:
        required=max(threshold,build.envelope.material()['min_branch_n'])
        if n<required or m['source_c4_handoff_ref']!=build.envelope.ref.as_dict():
            raise Held('C6 replay changed source root or disclosure threshold')
        path=r.run_v3_sourcefree_context_path(
            envelope=build.envelope,external_pin=build.external_pin,
            starting_conditions={c['axis']:c['exact_state'] for c in context},
            steps=(),seed=entry.seed,min_context_n=required)
        if path.ref.as_dict()!=m['source_c5_path_ref']:
            raise Held('C6 replay changed C5 path or seed')
        # Native world-prefix wrapper performs pinned C6 replay internally.
        world=as_nonissuing_world_conditioned_prefix(
            receipt=entry.receipt,envelope=build.envelope,external_pin=build.external_pin,
            path=path,expected_receipt_ref=entry.expected_ref)
        if world.step['state']!=HELD_WORLD_STATE or world.step['cells']:
            raise Held('unlicensed positive replay world result')
        result.append((entry.receipt,world))
    end_owner,end_q=r._resolve(s,finding)
    if end_q.ref!=q.ref or end_owner._question_root()!=owner._question_root() or s.calls!=calls:
        raise Held('C6 replay changed retained source or acquired new evidence')
    return tuple(result)
