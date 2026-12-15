"""Independent B proposal, not installed native code.

Project only the H13 world-backed receipt out of a semantic packet copy.
The native owner retains exact world receipt and qualified standing. No
blanket stripping of historical formation, personal meanings or known wages.
"""
from copy import deepcopy


def project_work_care_analyst_receipts(packet):
    """Conserve the packet except the exact typed H13 analyst receipt.

    Only a receipt under its own recurrent work/care basis is elided. A
    separately actor-received wage sign is not the H13 objective receipt.
    A typed H13 receipt copied by an alternate enclosing path is elided too.
    IDs used as native selection handles are intentionally not rewritten.
    This is a narrowly scoped alternative, not a universal visibility proof.
    """
    def is_receipt(x):
        return (isinstance(x, dict)
                and x.get('not_actor_accessible_account_or_current_work_permission') is True
                and isinstance(x.get('source_ref'), str)
                and isinstance(x.get('settlements'), list)
                and len(x['settlements']) == 3
                and all(isinstance(row, dict) and 'settlement_kind' in row
                        and 'material_claim_digest' in row for row in x['settlements']))

    # Reconstruct dict/list paths in an independent packet copy at the
    # existing provider boundary. Never edit
    # native records or use this projected view to reconstruct standing.
    def walk(x):
        if isinstance(x, dict):
            if is_receipt(x):
                return {'id': x.get('id'), 'source_ref': x['source_ref'],
                        'objective_work_care_receipt_withheld_from_semantic_view': True}
            return {k: walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return deepcopy(x)
    return walk(packet)


def project_work_care_without_receipt_identity(packet):
    """Alternative for noninterference court, not selected production policy.

    Native readsets may contain receipt IDs; they are analyst provenance, not
    actor-choice handles. Remove only identities of typed H13 receipts from the
    projected semantic copy. Preserve basis and actual occurrence handles.
    Never use this result to execute or validate the world.
    """
    receipt_ids=set()
    def collect(x):
        if isinstance(x,dict):
            if x.get('not_actor_accessible_account_or_current_work_permission') is True and isinstance(x.get('settlements'),list):
                if isinstance(x.get('id'),str):receipt_ids.add(x['id'])
            for v in x.values():collect(v)
        elif isinstance(x,list):
            for v in x:collect(v)
    collect(packet)
    projected=project_work_care_analyst_receipts(packet)
    def hide(x):
        if isinstance(x,dict):
            if x.get('objective_work_care_receipt_withheld_from_semantic_view') is True:
                return {k:hide(v) for k,v in x.items() if k!='id'}
            return {k:hide(v) for k,v in x.items()}
        if isinstance(x,list):
            return [hide(v) for v in x if not (isinstance(v,str) and v in receipt_ids)]
        return x
    return hide(projected)
