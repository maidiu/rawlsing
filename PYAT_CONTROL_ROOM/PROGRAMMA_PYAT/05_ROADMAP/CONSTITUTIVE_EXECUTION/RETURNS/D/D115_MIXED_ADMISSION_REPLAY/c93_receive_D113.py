def receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None):
    return _receive(p,admitted=admitted,warrant=warrant,history_limits=history_limits,lineage_limits=lineage_limits)


def _receive(p,*,admitted,warrant,history_limits=None,lineage_limits=None,replay=None):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    reader=prepare if replay is None else lambda *a,**kw:_prepare(*a,**kw,replay=replay)
    if (type(p) is not Prepared or p.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES' or not warrant
            or any(not contains(x) for x in dependencies(p)) or reader(p.search,admitted=admitted,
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


def _verify_with_family(root,*,admitted,history_limits=None,lineage_limits=None):
    """Return only the fresh family replay of this exact verification.

    Foreign/mutable carriers keep the original independent cold path.
    No caller-provided receipt or admission result can enter this path.
    """
    def plain(v,keys):
        return v is None or (type(v) is dict and all(type(k) is str and k in keys and type(n) is int for k,n in v.items()))
    p=root.derivation
    eligible=(type(root) is LineageTerminalIntent and type(p) is Prepared
        and type(p.search) is Search and type(p.search.history) is Family
        and root.family is p.search.history and type(admitted) is tuple
        and plain(lineage_limits,('group_budget','node_budget','family_budget'))
        and (history_limits is None or (type(history_limits) is dict and all(
            type(k) is str and k in ('material_limits','gate_limits','state_budget','edge_budget')
            and (plain(v,('budget','alternative_budget')) if k=='material_limits' else
                 plain(v,('node_budget','alternative_budget','actor_budget')) if k=='gate_limits' else type(v) is int)
            for k,v in history_limits.items()))))
    if eligible:
        from C67_MATERIAL_DISCOVERY import _immutable_digest_value, _DigestFallback
        try:_immutable_digest_value((root,admitted))
        except (_DigestFallback,RecursionError):eligible=False
    if not eligible:
        verify(root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
        return None
    replay=[]
    if _receive(p,admitted=admitted,warrant=root.warrant,history_limits=history_limits,
                lineage_limits=lineage_limits,replay=replay)!=root:
        raise DiscoveryHold('changed situated terminal root')
    return replay[0] if len(replay)==1 else None
