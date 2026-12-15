"""Read-only exact-version navigation across explicitly shared construction relations.
No transitive traversal, causal inference, new direct coverage, or graph writes.
Candidate helper to be incorporated by MINE-A, not a new native graph authority.
"""
SHARED=('shared_construction_relationship','proposed_shared_construction_relationship')
ENTRY={'correspondence_basis','existing_correspondence_additional_evidence','actual_relation_basis','source_criterion','specified_native_constituent_scope'}
TARGET={'existing_transformation_exact_member','existing_transformation','qualified_closing_or_independent_member'}
DIRECT={'specified_constituent','specified_requirement','required_relation_basis'}

def shared_context(c,focus,limit=5,offset=0):
    from neighbor_mine_org import current,participant_bindings
    if not 1<=limit<=30 or offset<0: raise ValueError('SHARED_CONTEXT_QUERY_BOUND')
    def incoming(i):
        return c.execute('''select h.object_id,h.version,v.relation_type,p.role,p.endpoint_version,p.binding_grade from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where p.endpoint_id=? order by h.object_id,p.ordinal''',(i,)).fetchall()
    def edge(i,row):
        rid,rv,typ,role,pin,grade=row
        q=current(c,i)
        return {'relation':rid,'relation_version':rv,'relation_type':typ,'endpoint':i,'asserted_version':pin,'current_version':q['version'],'role':role,'binding_grade':grade,'disposition':'EXACT_PIN_CURRENT' if pin==q['version'] and grade=='EXACT_PROJECTED_VERSION' else 'HELD_NO_AUTOMATIC_REBIND'}
    def good(e):return e['disposition']=='EXACT_PIN_CURRENT'
    seeds={focus:[]};held=[];routes=[]
    q=current(c,focus)
    for r in incoming(focus):
        if r[2]=='required_actual_correspondence' and r[3] in DIRECT:
            e=edge(focus,r)
            if good(e):seeds.setdefault(r[0],[e])
            else:held.append([e])
    joins={}
    if q['relation_type'] in SHARED:joins[(focus,focus)]=[]
    for seed,path in sorted(seeds.items()):
        for r in incoming(seed):
            if r[2] not in SHARED or r[3] not in ENTRY:continue
            e=edge(seed,r)
            if good(e):joins[(r[0],seed)]=path+[e]
            else:held.append(path+[e])
    for (rid,seed),path in sorted(joins.items()):
        record=current(c,rid)
        for b in participant_bindings(c,record['version']):
            if b['role'] not in TARGET:continue
            end=b['current_endpoint'];pin=b['asserted_endpoint']
            # No cross-kind promotion, interfront hop, or identity-only binding.
            if not end or end['kind']!='transformation':continue
            target={'relation':rid,'relation_version':record['version'],'relation_type':record['relation_type'],'endpoint':end['id'],'asserted_version':pin['version'] if pin else None,'current_version':end['version'],'role':b['role'],'binding_grade':b['binding_grade'],'disposition':'EXACT_PIN_CURRENT' if b['disposition']=='EXACT_PIN_CURRENT' and b['binding_grade']=='EXACT_PROJECTED_VERSION' else 'HELD_NO_AUTOMATIC_REBIND'}
            if not good(target):held.append(path+[target]);continue
            routes.append({'transformation':end['id'],'version':end['version'],'shared_relation':rid,'route':path+[target],'qualification':'EXPLICIT_SHARED_CONSTRUCTION_CONTEXT_NOT_DIRECT_REQUIREMENT_OR_CAUSAL_DEPENDENCY'})
    return {'scope':'BOUNDED_EXACT_VERSION_SHARED_CONTEXT_NOT_TRANSITIVE_OR_REALIZATION','transformation_total':len({r['transformation'] for r in routes}),'route_total':len(routes),'offset':offset,'routes':routes[offset:offset+limit],'held_route_total':len(held),'held_routes':held[offset:offset+limit]}
