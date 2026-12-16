def _verify(p,root,claims,*,admitted,history_limits=None,lineage_limits=None,joined_inventory=False):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES'
            or p.search.root!=root or p.claims!=claims or any(x not in admitted for x in dependencies(p))):
        raise DiscoveryHold('unadmitted or changed situated reproductive derivation')
    inventory=None
    if joined_inventory:
        from C99_INTERINSTITUTIONAL_REPRODUCTION import Search as JoinedSearch, _prepare_inventory
        joined_inventory=type(p.search) is JoinedSearch
    if joined_inventory:
        actual,inventory=_prepare_inventory(p.search,admitted=admitted,history_limits=history_limits,
                        lineage_limits=lineage_limits,node_budget=p.node_budget,course_budget=p.course_budget)
    else:
        actual=prepare(p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       node_budget=p.node_budget,course_budget=p.course_budget)
    if actual!=p:raise DiscoveryHold('unadmitted or changed situated reproductive derivation')
    return inventory


def verify(p,root,claims,*,admitted,history_limits=None,lineage_limits=None):
    _verify(p,root,claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)


def _verify_joined_inventory(p,root,claims,*,admitted,history_limits=None,lineage_limits=None):
    """Private same-operation derivation replay, never caller-supplied evidence."""
    return _verify(p,root,claims,admitted=admitted,history_limits=history_limits,
                   lineage_limits=lineage_limits,joined_inventory=True)
