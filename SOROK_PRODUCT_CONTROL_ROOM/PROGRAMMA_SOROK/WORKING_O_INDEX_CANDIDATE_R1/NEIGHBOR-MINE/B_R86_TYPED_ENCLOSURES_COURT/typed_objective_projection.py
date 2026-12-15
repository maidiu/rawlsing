"""B bounded source-owner alternative, not installed in native code.
Builds on exact IE149 projection; identifies two additional receipt types by
exact native schema and stable identity, not general hidden-cause flag.
"""
from um_sorok_organism.types import stable_id
from ie149_projection_excerpt import _semantic_private_settlement_projection as ie149
SCHEMAS={
    'work_care_obstruction_world_receipt':frozenset(('id','source_ref','obstruction_ref','obstruction_digest','not_actor_knowledge_of_hidden_cause')),
    'work_care_reopening_world_receipt':frozenset(('id','source_ref','relation_ref','event_ref','occurrence_digest','material_claim_ref','material_claim_digest','not_actor_knowledge_of_hidden_cause')),
}
def project(p):
    def extra(v):
        if isinstance(v,list):return [extra(x) for x in v]
        if isinstance(v,dict):
            if v.get('not_actor_knowledge_of_hidden_cause') is True:
                for prefix,keys in SCHEMAS.items():
                    if v.keys()==keys and v['id']==stable_id(prefix,{k:x for k,x in v.items() if k!='id'}):
                        return {'id':v['id'],'audit_only_details_withheld':True}
            return {k:extra(x) for k,x in v.items()}
        return v
    return ie149(extra(p))
