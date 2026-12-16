def verify(p,root,claims,*,admitted,history_limits=None,lineage_limits=None):
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES'
            or p.search.root!=root or p.claims!=claims or any(x not in admitted for x in dependencies(p))
            or prepare(p.search,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                       node_budget=p.node_budget,course_budget=p.course_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated reproductive derivation')
