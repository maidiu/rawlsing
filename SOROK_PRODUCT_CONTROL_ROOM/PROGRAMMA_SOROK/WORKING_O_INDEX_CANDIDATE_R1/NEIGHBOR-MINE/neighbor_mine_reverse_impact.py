"""Finite native documentary reverse-IMPACT extension; no graph writes."""
def constructional_reverse_impact(c, focus, limit, offset):
    """Version-qualified documentary paths, not inferred call or causal edges."""
    from collections import defaultdict, deque
    from neighbor_mine_org import current,endpoint_binding,participant_bindings
    routes=defaultdict(dict); pending=deque(); visited=set(); held=[]
    actual_kinds={'actual_module','actual_class','actual_function','actual_async_function','actual_state','actual_relation'}
    actual_roles={'actual_relation_witness','actual_relation_witness_or_explicit_adverse','actual_source_and_witness_basis','actual_source_boundary','adjacent_actual_relation_not_target_witness','adjacent_non_equivalent_source_boundary','adjacent_not_equivalent_witness','adjacent_or_source_boundary_not_realization','bounded_actual_witness','inspected_actual_owner_surface','source_inspected_boundary_not_execution','source_route_not_runtime_witness','source_qualified_correspondence_basis'}
    transform_roles={'actual_relation_basis','actual_owner_surface','correspondence_basis','source_boundary'}
    shared_roles={'existing_transformation_exact_member','qualified_closing_or_independent_member','common_writer_adjacent_actual_context','original_body_level_actual_reference','source_qualified_context','original_B31_common_scope','prior_shared_construction_relationship','distinct_common_author_actual_boundary','distinct_common_author_actual_boundary_not_same_reader','distinct_common_author_actual_time_boundary_not_same_reader'}
    def incoming(i):
        return c.execute('''SELECT v.object_id,v.version,o.kind,v.relation_type,p.endpoint_id,p.endpoint_version,p.native_reference,p.role,p.binding_grade FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_version v ON v.version=h.version JOIN org_object o ON o.id=v.object_id WHERE p.endpoint_id=? ORDER BY v.object_id,p.ordinal''',(i,)).fetchall()
    def outgoing(i):
        return c.execute('''SELECT v.object_id,v.version,o.kind,v.relation_type,p.endpoint_id,p.endpoint_version,p.native_reference,p.role,p.binding_grade FROM org_head h JOIN org_version v ON v.version=h.version JOIN org_object o ON o.id=v.object_id JOIN org_participant p ON p.version=h.version WHERE h.object_id=? ORDER BY p.ordinal''',(i,)).fetchall()
    def add(row, direction, category, path, follow=False):
        rid,rv,kind,typ,eid,ev,native,role,bg=row
        binding=endpoint_binding(c,eid,ev,native,role,bg)
        step={'relation_id':rid,'relation_version':rv,'relation_type':typ,'direction':direction,'binding':binding}
        newpath=path+[step]
        target=rid if direction=='incoming' else eid
        if binding['disposition']!='EXACT_PIN_CURRENT':
            held.append({'route':newpath,'qualification':'NO_AUTOMATIC_REBIND_OR_PROPAGATION'});return
        if target is None:return
        key=(target,tuple((x['relation_id'],x['relation_version'],x['direction'],x['binding']['role'],x['binding']['native_reference']) for x in newpath))
        if category:routes[category][key]=(target,newpath)
        if follow and target not in visited:pending.append((target,newpath))
    q=current(c,focus);pending.append((focus,[]))
    while pending:
        i,path=pending.popleft()
        if i in visited:continue
        visited.add(i);now=current(c,i);k=now['kind'];t=now['relation_type'];is_actual=k in actual_kinds or (i.startswith('ACTUAL-REL:R87:') and t and t.startswith('actual_'))
        if k=='transformation' and i==focus:routes['transformations'][(i,())]=(i,[])
        if t=='proposed_shared_construction_relationship' and i==focus:
            routes['shared_relationships'][(i,())]=(i,[])
            for r in outgoing(i):
                if r[4] and current(c,r[4])['kind']=='transformation' and r[7] in shared_roles:
                    add(r,'outgoing','transformations',path)
        for r in incoming(i):
            rid,rv,rk,rt,eid,ev,native,role,bg=r
            if k=='actual_module' and rk in actual_kinds and role=='declared_in':
                add(r,'incoming',None,path,True)
            elif t=='specified_causal_relation' and rt=='required_actual_correspondence' and role=='required_relation_basis':
                add(r,'incoming','correspondence',path,True)
            elif is_actual and rid.startswith('ACTUAL-REL:R87:') and rt=='actual_bounded_constitutive_circuit' and role=='executed_exact_synthetic_owner_contrast' and not path:
                add(r,'incoming','actual_context',path,True)
            elif is_actual and rid.startswith(('ACTUAL-REL:R87:','ACTUAL-STATE:R87:')) and rt and rt.startswith('actual_') and (not i.startswith('ACTUAL-REL:R87:') or (role=='inherited_actual_context' and sum(x['relation_id'].startswith('ACTUAL-REL:R87:') for x in path)<2)):
                add(r,'incoming','actual_context',path,True)
            elif (is_actual or t=='proposed_shared_construction_relationship') and rt=='required_actual_correspondence' and role in actual_roles:
                add(r,'incoming','correspondence',path,True)
            elif (is_actual or t=='required_actual_correspondence') and rk=='transformation' and rt in {'construction_residual','derived_remaining_transformation'} and role in transform_roles:
                add(r,'incoming','transformations',path,True)
            elif (is_actual or k=='transformation' or t=='proposed_shared_construction_relationship') and rt=='proposed_shared_construction_relationship' and role in shared_roles:
                add(r,'incoming','shared_relationships',path)
        if t=='required_actual_correspondence' and i==focus:routes['correspondence'][(i,())]=(i,[])
    # Report only explicit inter-front bindings of a reached shared record; do not traverse neighboring fronts.
    seen_shared=set()
    for i,path in routes['shared_relationships'].values():
        if i in seen_shared:continue
        seen_shared.add(i)
        for r in outgoing(i):
            if r[7].startswith('conditional_related_front:') or r[7] in {'qualified_interfront_dependency_not_compulsory_order','qualified_related_front','related_existing_front_not_compulsory_prerequisite'}:
                add(r,'outgoing','interfront_dependencies',path)
    result={'focus':q,'qualification':'Recorded exact-version navigation only. Declaration, correspondence, residual, shared context and conditional inter-front membership are distinct; no inferred causal dependency, compulsory order or absence claim. Each target has a recorded path. One explicit inherited_actual_context extension is allowed after a direct actual relation; other inherited-witness chains are not traversed. Exact required_relation_basis and directly focused executed_exact_synthetic_owner_contrast entries are navigable; neither confers causal authority. Alternative paths through an already visited intermediate are not exhaustively enumerated.','held_route_count':len(held),'held_routes':held[offset:offset+limit]}
    for category in ('actual_context','correspondence','transformations','shared_relationships','interfront_dependencies'):
        # one deterministic representative per target; retain the original records and all explicit participant bindings for shared/transform targets.
        by_id={}
        for target,path in routes[category].values():by_id.setdefault(target,path)
        entries=[]
        for target in sorted(by_id)[offset:offset+limit]:
            record=current(c,target,category in {'transformations','shared_relationships'})
            entry={'record':record,'route':by_id[target]}
            if category=='shared_relationships':
                entry['participant_bindings']=participant_bindings(c,record['version'])
            elif category=='transformations':
                entry['participant_count']=c.execute('SELECT count(*) FROM org_participant WHERE version=?',(record['version'],)).fetchone()[0]
                entry['version_expansion']='inspect-version with exact identity and version for all historical bindings'
            entries.append(entry)
        result[category]={'total':len(by_id),'offset':offset,'entries':entries}
    return result
