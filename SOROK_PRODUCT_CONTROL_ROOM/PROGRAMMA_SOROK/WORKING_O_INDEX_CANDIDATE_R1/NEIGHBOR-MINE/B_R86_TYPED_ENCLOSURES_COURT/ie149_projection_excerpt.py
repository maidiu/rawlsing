def _semantic_private_settlement_projection(value):
    """Remove the new RŪḤ audit-only settlement detail at the model boundary.

    The actor-facing development packet intentionally carries personal
    episode handles. Full forms and graph evidence may also enter a later
    packet; redact their nested objective receipts, without mutating native
    state or changing the actor's own actually received signs. Keep the
    stable source handle only. This is not a general privacy certification.
    """
    if isinstance(value,list):
        return [_semantic_private_settlement_projection(q) for q in value]
    if isinstance(value,dict):
        # MINE-B actual alternate enclosing path: identify the typed H13
        # objective settlement itself, not a particular roster path. This
        # does not redact independently received wage cues or rewrite IDs.
        if (value.get('not_actor_accessible_account_or_current_work_permission') is True
                and isinstance(value.get('source_ref'),str)
                and isinstance(value.get('settlements'),list) and len(value['settlements'])==3
                and all(isinstance(row,dict) and 'settlement_kind' in row
                        and 'material_claim_digest' in row for row in value['settlements'])):
            return {'id':value.get('id'),'audit_only_details_withheld':True}
        out={}
        for k,v in value.items():
            if (k in ('objective_settlements','objective_work_obstruction','objective_work_reopening','objective_care_exploration')
                    and isinstance(v,dict)
                    and (v.get('not_actor_accessible_account_or_current_work_permission') is True
                         or v.get('not_actor_knowledge_of_hidden_cause') is True)):
                out[k]={'id':v.get('id'),'audit_only_details_withheld':True}
            else:out[k]=_semantic_private_settlement_projection(v)
        return out
    return value
