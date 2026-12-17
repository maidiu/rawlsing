"""Candidate dual-channel receiver: independent TEST_ONLY material world and held C6.

No N9/N10W grant, crosswalk, route selection, person, or empirical support for
structural relations. A selected-world receipt and retained C6 receipt have
separate owners; neither derives validity from the other.
"""
from c6_provision_replay import replay_provisions
from mastra.families import Held
from rawlsing_next.pre553_c6_seam_contextual_entrances import HELD_WORLD_STATE
from rawlsing_next.pre553_empirical_objects import canonicalize, semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog, SelectedSnapshot
from rawlsing_next.sourcefree_world.nonparent import structural_options


def read_independent_context(s, finding, entries, *, catalog, snapshot,
                             expected_snapshot_hash, budget_tokens=5,
                             packet_budget=128, course_context=None):
    if type(catalog) is not SelectedWorldCatalog or type(snapshot) is not SelectedSnapshot:
        raise Held('exact incumbent test-only selected world required')
    if snapshot.snapshot_hash != expected_snapshot_hash:
        raise Held('independently pinned selected snapshot required')
    snapshot.verify()
    if (snapshot.material['purpose'] != 'TEST_ONLY_CONTEXT' or
            snapshot.material['operative_N9'] or snapshot.material['operative_CURRENT']):
        raise Held('test-only world context required')
    if type(budget_tokens) is not int or budget_tokens < 0:
        raise ValueError('exact nonnegative modeled resource budget required')
    calls = s.calls
    authority_before = semantic_hash([catalog.revocations, sorted(catalog.revoked)])
    replayed = replay_provisions(s, finding, entries, packet_budget=packet_budget)
    if not replayed:
        raise Held('nonempty independently pinned C6 proposals required')
    reads = {}
    def read(key):
        value = catalog.read(snapshot, key)
        reads[key] = canonicalize(value)
        return value
    routes = structural_options(read, budget_tokens=budget_tokens)
    modeled = None
    if course_context is not None:
        from C41_PRACTICE_CHANGE import read_modeled_course_context
        from C56_WORLD_MATERIAL import verify_context_world
        verify_context_world(course_context,catalog,snapshot)
        modeled = read_modeled_course_context(course_context)
    # Revalidate the same retained finding after both independent reads.
    # Do not replay C6 again, obtain a new source, or read the world's own
    # empirical slot. World source identity does not authorize C6 use.
    from mastra import recipient as r
    r._resolve(s, finding)
    catalog.verify()
    snapshot.verify()
    if (semantic_hash([catalog.revocations, sorted(catalog.revoked)]) != authority_before
            or s.calls != calls):
        raise Held('authority or source acquisition changed during independent read')
    proposals = []
    for packet, world in replayed:
        if world.step['state'] != HELD_WORLD_STATE or world.step['cells'] or world.step['denominator'] is not None:
            raise Held('C6 world handoff must remain held')
        proposals.append({'packet_ref':packet.ref.as_dict(), 'world_prefix':canonicalize(world.step)})
    material = canonicalize({
        'grade':'SOURCEFREE_INDEPENDENT_CONTEXT_NOT_WORLD_ADMISSION',
        'structural':{'snapshot_hash':snapshot.snapshot_hash,'budget_tokens':budget_tokens,
                      'routes':routes,'reads':reads},
        'empirical_proposals':proposals,
        **({'modeled_course_inquiry':modeled} if modeled is not None else {}),
        'crosswalk':None,'combined_route_eligibility':None,'route_probability':None,
        'world_or_actor_issuer':None,'actor_state_transition':None,
        'operative_N9':False,'operative_N10W':False,
    })
    return {'receipt_hash':semantic_hash(material),'material':material}
