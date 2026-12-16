def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' or not warrant
            or any(not contains(x) for x in dependencies(p)) or prepare(p.search,admitted=admitted,
                history_limits=history_limits,lineage_limits=lineage_limits,node_budget=p.node_budget,
                opportunity_budget=p.opportunity_budget,collision_budget=p.collision_budget)!=p):
        raise DiscoveryHold('unadmitted or changed situated opportunity derivation')
    h=p.search.history
    return LineageTerminalIntent(h,p.constitution,warrant,p) if type(h) is Family else TerminalIntent(h,p.constitution,warrant,p)


def verify(root,*,admitted,history_limits=None,lineage_limits=None):
    p=root.derivation
    if type(p) is not Prepared:
        from C96_CONDITIONAL_REFORM import Prepared as Reform, verify as verify_reform
        if type(p) is Reform:return verify_reform(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        from C95_SITUATED_ACCESS_REVISION import verify as verify_revision
        return verify_revision(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if (receive(p,admitted=admitted,warrant=root.warrant,
                history_limits=history_limits,lineage_limits=lineage_limits)!=root):
        raise DiscoveryHold('changed situated terminal root')
